
from pydantic import BaseModel, ConfigDict
from datetime import date, datetime
from decimal import Decimal


class InvoiceResponse(BaseModel):

    id: int

    invoice_number: str

    booking_id: int

    guest_id: int

    room_id: int

    guest_name: str

    guest_email: str

    room_number: str

    check_in_date: date

    check_out_date: date

    total_nights: int

    price_per_night: Decimal

    subtotal: Decimal

    tax_percentage: Decimal

    tax_amount: Decimal

    grand_total: Decimal

    generated_at: datetime

    model_config = ConfigDict(from_attributes=True)
