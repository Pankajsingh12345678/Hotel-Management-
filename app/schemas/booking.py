
from pydantic import BaseModel, ConfigDict, Field
from datetime import date, datetime
from decimal import Decimal
from typing import Optional


# Create Booking
class BookingCreate(BaseModel):

    guest_id: int = Field(gt=0)

    room_id: int = Field(gt=0)

    check_in_date: date

    check_out_date: date

    total_amount: Decimal = Field(gt=0, max_digits=10, decimal_places=2)


# Update Booking
class BookingUpdate(BaseModel):

    guest_id: Optional[int] = Field(default=None, gt=0)

    room_id: Optional[int] = Field(default=None, gt=0)

    check_in_date: Optional[date] = None

    check_out_date: Optional[date] = None

    total_amount: Optional[Decimal] = Field(
        default=None,
        gt=0,
        max_digits=10,
        decimal_places=2
    )

    booking_status: Optional[str] = Field(
        default=None,
        max_length=30
    )


# Booking Response
class BookingResponse(BaseModel):

    id: int

    guest_id: int

    room_id: int

    check_in_date: date

    check_out_date: date

    total_amount: Decimal

    booking_status: str

    created_at: datetime

    model_config = ConfigDict(from_attributes=True)
