
from datetime import datetime, timezone
from decimal import Decimal

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.database import get_db
from app.models.payment import Payment
from app.models.invoice import Invoice
from app.models.user import User
from app.security import require_permission

from app.schemas.payment import (
    PaymentCreate,
    PaymentStatusUpdate,
    PaymentResponse
)


router = APIRouter(
    prefix="/payments",
    tags=["Payment Management"]
)


# 1. Create Payment
@router.post(
    "/",
    response_model=PaymentResponse,
    status_code=201
)
def create_payment(
    payment_data: PaymentCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_permission("payments.create"))
):

    invoice = db.query(Invoice).filter(
        Invoice.id == payment_data.invoice_id
    ).with_for_update().first()

    if not invoice:
        raise HTTPException(
            status_code=404,
            detail="Invoice not found"
        )

    if payment_data.transaction_reference:
        existing_reference = db.query(Payment).filter(
            Payment.transaction_reference ==
            payment_data.transaction_reference
        ).first()

        if existing_reference:
            raise HTTPException(
                status_code=400,
                detail="Transaction reference already exists"
            )

    existing_payments = db.query(Payment).filter(
        Payment.invoice_id == payment_data.invoice_id,
        Payment.payment_status.in_(["Completed", "Pending"])
    ).all()

    already_reserved = sum(
        (
            Decimal(str(payment.amount))
            for payment in existing_payments
        ),
        Decimal("0.00")
    )

    remaining_amount = (
        Decimal(str(invoice.grand_total)) - already_reserved
    )

    if payment_data.amount > remaining_amount:
        raise HTTPException(
            status_code=400,
            detail=f"Payment exceeds remaining invoice amount: {remaining_amount}"
        )

    new_payment = Payment(
        invoice_id=payment_data.invoice_id,
        amount=payment_data.amount,
        payment_method=payment_data.payment_method,
        payment_status="Pending",
        transaction_reference=payment_data.transaction_reference
    )

    try:
        db.add(new_payment)
        db.commit()
        db.refresh(new_payment)

        return new_payment

    except Exception:
        db.rollback()
        raise


# 2. Get All Payments with Search and Filters
@router.get(
    "/",
    response_model=list[PaymentResponse]
)
def get_all_payments(
    invoice_id: int | None = None,
    payment_status: str | None = None,
    payment_method: str | None = None,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_permission("payments.view"))
):

    query = db.query(Payment)

    if invoice_id is not None:
        if invoice_id <= 0:
            raise HTTPException(
                status_code=400,
                detail="Invoice ID must be greater than zero"
            )

        query = query.filter(
            Payment.invoice_id == invoice_id
        )

    if payment_status is not None:
        allowed_statuses = [
            "Pending",
            "Completed",
            "Failed",
            "Refunded"
        ]

        if payment_status not in allowed_statuses:
            raise HTTPException(
                status_code=400,
                detail="Invalid payment status"
            )

        query = query.filter(
            Payment.payment_status == payment_status
        )

    if payment_method is not None:
        allowed_methods = [
            "Cash",
            "UPI",
            "Card",
            "Bank Transfer"
        ]

        if payment_method not in allowed_methods:
            raise HTTPException(
                status_code=400,
                detail="Invalid payment method"
            )

        query = query.filter(
            Payment.payment_method == payment_method
        )

    return query.order_by(
        Payment.id.desc()
    ).all()


# 3. Get Payment Summary by Invoice ID
@router.get("/invoice/{invoice_id}/summary")
def get_invoice_payment_summary(
    invoice_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_permission("payments.view"))
):

    invoice = db.query(Invoice).filter(
        Invoice.id == invoice_id
    ).first()

    if not invoice:
        raise HTTPException(
            status_code=404,
            detail="Invoice not found"
        )

    payments = db.query(Payment).filter(
        Payment.invoice_id == invoice_id
    ).all()

    total_paid = sum(
        (
            Decimal(str(payment.amount))
            for payment in payments
            if payment.payment_status == "Completed"
        ),
        Decimal("0.00")
    )

    grand_total = Decimal(str(invoice.grand_total))

    remaining_amount = max(
        grand_total - total_paid,
        Decimal("0.00")
    )

    if total_paid >= grand_total:
        payment_status = "Paid"
    elif total_paid > 0:
        payment_status = "Partially Paid"
    else:
        payment_status = "Unpaid"

    return {
        "invoice_id": invoice.id,
        "invoice_number": invoice.invoice_number,
        "grand_total": grand_total,
        "total_paid": total_paid,
        "remaining_amount": remaining_amount,
        "payment_status": payment_status
    }


# 4. Get Payments by Invoice ID
@router.get(
    "/invoice/{invoice_id}",
    response_model=list[PaymentResponse]
)
def get_payments_by_invoice(
    invoice_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_permission("payments.view"))
):

    invoice = db.query(Invoice).filter(
        Invoice.id == invoice_id
    ).first()

    if not invoice:
        raise HTTPException(
            status_code=404,
            detail="Invoice not found"
        )

    return db.query(Payment).filter(
        Payment.invoice_id == invoice_id
    ).order_by(
        Payment.id.desc()
    ).all()


# 5. Get Payment by ID
@router.get(
    "/{payment_id}",
    response_model=PaymentResponse
)
def get_payment(
    payment_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_permission("payments.view"))
):

    payment = db.query(Payment).filter(
        Payment.id == payment_id
    ).first()

    if not payment:
        raise HTTPException(
            status_code=404,
            detail="Payment not found"
        )

    return payment


# 6. Update Payment Status
@router.patch(
    "/{payment_id}/status",
    response_model=PaymentResponse
)
def update_payment_status(
    payment_id: int,
    status_data: PaymentStatusUpdate,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_permission("payments.manage"))
):

    payment = db.query(Payment).filter(
        Payment.id == payment_id
    ).first()

    if not payment:
        raise HTTPException(
            status_code=404,
            detail="Payment not found"
        )

    invoice = db.query(Invoice).filter(
        Invoice.id == payment.invoice_id
    ).with_for_update().first()

    if not invoice:
        raise HTTPException(
            status_code=404,
            detail="Invoice not found"
        )

    payment = db.query(Payment).filter(
        Payment.id == payment_id
    ).with_for_update().first()

    new_status = status_data.payment_status
    current_status = payment.payment_status

    allowed_transitions = {
        "Pending": ["Completed", "Failed"],
        "Completed": ["Refunded"],
        "Failed": [],
        "Refunded": []
    }

    if new_status not in allowed_transitions.get(
        current_status, []
    ):
        raise HTTPException(
            status_code=400,
            detail=f"Cannot change payment status from {current_status} to {new_status}"
        )

    if new_status == "Completed":

        other_payments = db.query(Payment).filter(
            Payment.invoice_id == payment.invoice_id,
            Payment.payment_status.in_(["Completed", "Pending"]),
            Payment.id != payment.id
        ).all()

        already_reserved = sum(
            (
                Decimal(str(p.amount))
                for p in other_payments
            ),
            Decimal("0.00")
        )

        remaining_amount = (
            Decimal(str(invoice.grand_total)) - already_reserved
        )

        if payment.amount > remaining_amount:
            raise HTTPException(
                status_code=400,
                detail=f"Payment exceeds remaining invoice amount: {remaining_amount}"
            )

        payment.payment_date = datetime.now(timezone.utc)

    payment.payment_status = new_status

    try:
        db.commit()
        db.refresh(payment)

        return payment

    except Exception:
        db.rollback()
        raise
