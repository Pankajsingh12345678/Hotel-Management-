
from sqlalchemy import (
    Column,
    Integer,
    String,
    Date,
    DateTime,
    ForeignKey,
    Numeric
)
from sqlalchemy.sql import func

from app.database import Base


class Invoice(Base):
    __tablename__ = "invoices"

    id = Column(
        Integer,
        primary_key=True,
        index=True
    )

    invoice_number = Column(
        String(50),
        unique=True,
        nullable=False,
        index=True
    )

    booking_id = Column(
        Integer,
        ForeignKey("bookings.id"),
        unique=True,
        nullable=False
    )

    guest_id = Column(
        Integer,
        ForeignKey("guests.id"),
        nullable=False
    )

    room_id = Column(
        Integer,
        ForeignKey("rooms.id"),
        nullable=False
    )

    guest_name = Column(
        String(100),
        nullable=False
    )

    guest_email = Column(
        String(255),
        nullable=False
    )

    room_number = Column(
        String(50),
        nullable=False
    )

    check_in_date = Column(
        Date,
        nullable=False
    )

    check_out_date = Column(
        Date,
        nullable=False
    )

    total_nights = Column(
        Integer,
        nullable=False
    )

    price_per_night = Column(
        Numeric(10, 2),
        nullable=False
    )

    subtotal = Column(
        Numeric(10, 2),
        nullable=False
    )

    tax_percentage = Column(
        Numeric(5, 2),
        nullable=False,
        default=0
    )

    tax_amount = Column(
        Numeric(10, 2),
        nullable=False,
        default=0
    )

    grand_total = Column(
        Numeric(10, 2),
        nullable=False
    )

    generated_at = Column(
        DateTime(timezone=True),
        server_default=func.now()
    )
