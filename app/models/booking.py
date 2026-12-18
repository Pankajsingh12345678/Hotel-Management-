
from sqlalchemy import (
    Column,
    Integer,
    Date,
    DateTime,
    ForeignKey,
    String,
    Numeric
)
from sqlalchemy.sql import func
from sqlalchemy.orm import relationship

from app.database import Base


class Booking(Base):
    __tablename__ = "bookings"

    id = Column(Integer, primary_key=True, index=True)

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

    check_in_date = Column(Date, nullable=False)

    check_out_date = Column(Date, nullable=False)

    total_amount = Column(
        Numeric(10, 2),
        nullable=False
    )

    booking_status = Column(
        String(30),
        default="Pending",
        nullable=False
    )

    created_at = Column(
        DateTime(timezone=True),
        server_default=func.now()
    )

    guest = relationship("Guest")

    room = relationship("Room")
