
from pydantic import BaseModel, ConfigDict
from datetime import date, datetime
from decimal import Decimal


class InvoiceResponse(BaseModel):

    invoice_number: str

    booking_id: int

    guest_id: int

    guest_name: str

    guest_email: str

    room_id: int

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
