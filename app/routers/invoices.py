
from uuid import uuid4
from decimal import Decimal
from io import BytesIO
from datetime import date, timedelta

from fastapi import APIRouter, Depends, HTTPException, status
from fastapi.responses import StreamingResponse
from sqlalchemy.orm import Session
from sqlalchemy import or_

from reportlab.lib import colors
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import getSampleStyleSheet
from reportlab.lib.units import mm
from reportlab.platypus import (
    SimpleDocTemplate,
    Paragraph,
    Spacer,
    Table,
    TableStyle
)

from app.database import get_db
from app.models.invoice import Invoice
from app.models.booking import Booking
from app.models.guest import Guest
from app.models.room import Room
from app.models.user import User

from app.schemas.invoice import InvoiceResponse
from app.config import INVOICE_TAX_PERCENTAGE

from app.security import require_permission


router = APIRouter(
    prefix="/invoices",
    tags=["Invoice Management"]
)


# 1. GENERATE INVOICE
@router.post(
    "/booking/{booking_id}",
    response_model=InvoiceResponse,
    status_code=status.HTTP_201_CREATED
)
def generate_invoice(
    booking_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(
        require_permission("invoices.create")
    )
):
    booking = db.query(Booking).filter(
        Booking.id == booking_id
    ).first()

    if not booking:
        raise HTTPException(
            status_code=404,
            detail="Booking not found"
        )

    if booking.booking_status == "Cancelled":
        raise HTTPException(
            status_code=400,
            detail="Cannot generate invoice for cancelled booking"
        )

    existing_invoice = db.query(Invoice).filter(
        Invoice.booking_id == booking_id
    ).first()

    if existing_invoice:
        return existing_invoice

    guest = db.query(Guest).filter(
        Guest.id == booking.guest_id
    ).first()

    if not guest:
        raise HTTPException(
            status_code=404,
            detail="Guest not found"
        )

    room = db.query(Room).filter(
        Room.id == booking.room_id
    ).first()

    if not room:
        raise HTTPException(
            status_code=404,
            detail="Room not found"
        )

    total_nights = (
        booking.check_out_date - booking.check_in_date
    ).days

    price_per_night = Decimal(
        str(room.price_per_night)
    )

    subtotal = Decimal(
        str(booking.total_amount)
    )

    tax_percentage = Decimal(
        str(INVOICE_TAX_PERCENTAGE)
    )

    if tax_percentage < 0 or tax_percentage > 100:
        raise HTTPException(
            status_code=500,
            detail="Invalid invoice tax configuration"
        )

    tax_amount = (
        subtotal * tax_percentage / Decimal("100")
    ).quantize(Decimal("0.01"))

    grand_total = subtotal + tax_amount

    invoice_number = (
        f"INV-{booking_id}-{uuid4().hex[:8].upper()}"
    )

    new_invoice = Invoice(
        invoice_number=invoice_number,
        booking_id=booking.id,
        guest_id=guest.id,
        room_id=room.id,
        guest_name=guest.full_name,
        guest_email=guest.email,
        room_number=room.room_number,
        check_in_date=booking.check_in_date,
        check_out_date=booking.check_out_date,
        total_nights=total_nights,
        price_per_night=price_per_night,
        subtotal=subtotal,
        tax_percentage=tax_percentage,
        tax_amount=tax_amount,
        grand_total=grand_total
    )

    try:
        db.add(new_invoice)
        db.commit()
        db.refresh(new_invoice)

        return new_invoice

    except Exception:
        db.rollback()
        raise


# 2. GET ALL INVOICES WITH SEARCH AND FILTERS
@router.get(
    "/",
    response_model=list[InvoiceResponse]
)
def get_all_invoices(
    search: str | None = None,
    booking_id: int | None = None,
    from_date: date | None = None,
    to_date: date | None = None,
    db: Session = Depends(get_db),
    current_user: User = Depends(
        require_permission("invoices.view")
    )
):
    if from_date and to_date and from_date > to_date:
        raise HTTPException(
            status_code=400,
            detail="from_date cannot be later than to_date"
        )

    query = db.query(Invoice)

    if search and search.strip():
        search_term = f"%{search.strip()}%"

        query = query.filter(
            or_(
                Invoice.invoice_number.ilike(search_term),
                Invoice.guest_name.ilike(search_term),
                Invoice.guest_email.ilike(search_term)
            )
        )

    if booking_id is not None:
        query = query.filter(
            Invoice.booking_id == booking_id
        )

    if from_date is not None:
        query = query.filter(
            Invoice.generated_at >= from_date
        )

    if to_date is not None:
        next_day = to_date + timedelta(days=1)

        query = query.filter(
            Invoice.generated_at < next_day
        )

    return query.order_by(
        Invoice.id.desc()
    ).all()


# 3. DOWNLOAD INVOICE PDF
@router.get("/{invoice_id}/pdf")
def download_invoice_pdf(
    invoice_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(
        require_permission("invoices.view")
    )
):
    invoice = db.query(Invoice).filter(
        Invoice.id == invoice_id
    ).first()

    if not invoice:
        raise HTTPException(
            status_code=404,
            detail="Invoice not found"
        )

    buffer = BytesIO()

    document = SimpleDocTemplate(
        buffer,
        pagesize=A4,
        rightMargin=20 * mm,
        leftMargin=20 * mm,
        topMargin=20 * mm,
        bottomMargin=20 * mm
    )

    styles = getSampleStyleSheet()
    elements = []

    elements.append(
        Paragraph("HOTEL MANAGEMENT SYSTEM", styles["Title"])
    )

    elements.append(Spacer(1, 10))

    elements.append(
        Paragraph("INVOICE", styles["Heading1"])
    )

    elements.append(Spacer(1, 15))

    invoice_data = [
        ["Invoice Number", invoice.invoice_number],
        ["Booking ID", str(invoice.booking_id)],
        ["Guest Name", invoice.guest_name],
        ["Guest Email", invoice.guest_email],
        ["Room Number", invoice.room_number],
        ["Check-in Date", str(invoice.check_in_date)],
        ["Check-out Date", str(invoice.check_out_date)],
        ["Total Nights", str(invoice.total_nights)],
        ["Price Per Night", f"INR {invoice.price_per_night}"],
        ["Subtotal", f"INR {invoice.subtotal}"],
        ["Tax Percentage", f"{invoice.tax_percentage}%"],
        ["Tax Amount", f"INR {invoice.tax_amount}"],
        ["Grand Total", f"INR {invoice.grand_total}"],
        ["Generated At", str(invoice.generated_at)]
    ]

    table = Table(
        invoice_data,
        colWidths=[55 * mm, 105 * mm]
    )

    table.setStyle(
        TableStyle([
            ("BACKGROUND", (0, 0), (0, -1), colors.lightgrey),
            ("TEXTCOLOR", (0, 0), (-1, -1), colors.black),
            ("GRID", (0, 0), (-1, -1), 0.5, colors.grey),
            ("FONTNAME", (0, 0), (-1, -1), "Helvetica"),
            ("FONTSIZE", (0, 0), (-1, -1), 9),
            ("PADDING", (0, 0), (-1, -1), 8),
            ("BACKGROUND", (0, -1), (-1, -1), colors.whitesmoke)
        ])
    )

    elements.append(table)

    document.build(elements)

    buffer.seek(0)

    filename = f"{invoice.invoice_number}.pdf"

    return StreamingResponse(
        buffer,
        media_type="application/pdf",
        headers={
            "Content-Disposition": f'attachment; filename="{filename}"'
        }
    )


# 4. GET INVOICE BY ID
@router.get(
    "/{invoice_id}",
    response_model=InvoiceResponse
)
def get_invoice(
    invoice_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(
        require_permission("invoices.view")
    )
):
    invoice = db.query(Invoice).filter(
        Invoice.id == invoice_id
    ).first()

    if not invoice:
        raise HTTPException(
            status_code=404,
            detail="Invoice not found"
        )

    return invoice
