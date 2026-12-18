
from pydantic import BaseModel, ConfigDict, Field
from decimal import Decimal
from datetime import datetime
from typing import Optional, Literal


class PaymentCreate(BaseModel):
    invoice_id: int = Field(gt=0)

    amount: Decimal = Field(
        gt=0,
        max_digits=10,
        decimal_places=2
    )

    payment_method: Literal[
        "Cash",
        "UPI",
        "Card",
        "Bank Transfer"
    ]

    transaction_reference: Optional[str] = Field(
        default=None,
        max_length=255
    )


class PaymentStatusUpdate(BaseModel):
    payment_status: Literal[
        "Pending",
        "Completed",
        "Failed",
        "Refunded"
    ]


class PaymentResponse(BaseModel):
    id: int
    invoice_id: int
    amount: Decimal
    payment_method: str
    payment_status: str
    transaction_reference: Optional[str]
    payment_date: Optional[datetime]
    created_at: datetime

    model_config = ConfigDict(from_attributes=True)
