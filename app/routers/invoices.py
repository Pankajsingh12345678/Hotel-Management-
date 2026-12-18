
from uuid import uuid4
from decimal import Decimal

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.database import get_db
from app.models.invoice import Invoice
from app.models.booking import Booking
from app.models.guest import Guest
from app.models.room import Room

from app.schemas.invoice import InvoiceResponse


router = APIRouter(
    prefix="/invoices",
    tags=["Invoice Management"]
)


# 1. Generate Invoice for Booking
@router.post(
    "/booking/{booking_id}",
    response_model=InvoiceResponse,
    status_code=201
)
def generate_invoice(
    booking_id: int,
    db: Session = Depends(get_db)
):

    # Find Booking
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

    # Check Existing Invoice
    existing_invoice = db.query(Invoice).filter(
        Invoice.booking_id == booking_id
    ).first()

    if existing_invoice:
        return existing_invoice

    # Find Guest
    guest = db.query(Guest).filter(
        Guest.id == booking.guest_id
    ).first()

    if not guest:
        raise HTTPException(
            status_code=404,
            detail="Guest not found"
        )

    # Find Room
    room = db.query(Room).filter(
        Room.id == booking.room_id
    ).first()

    if not room:
        raise HTTPException(
            status_code=404,
            detail="Room not found"
        )

    # Calculate Invoice
    total_nights = (
        booking.check_out_date - booking.check_in_date
    ).days

    price_per_night = Decimal(
        str(room.price_per_night)
    )

    subtotal = Decimal(str(booking.total_amount))

    # Tax is kept at zero until the applicable rate is configured.
    tax_percentage = Decimal("0.00")

    tax_amount = (
        subtotal * tax_percentage / Decimal("100")
    )

    grand_total = subtotal + tax_amount

    # Generate Unique Invoice Number
    invoice_number = (
        f"INV-{booking_id}-{uuid4().hex[:8].upper()}"
    )

    # Create Invoice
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


# 2. Get Invoice by ID
@router.get(
    "/{invoice_id}",
    response_model=InvoiceResponse
)
def get_invoice(
    invoice_id: int,
    db: Session = Depends(get_db)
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
