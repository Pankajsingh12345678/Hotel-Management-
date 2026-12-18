
from datetime import date

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.database import get_db
from app.models.booking import Booking
from app.models.guest import Guest
from app.models.room import Room
from app.schemas.booking import (
    BookingCreate,
    BookingResponse
)


router = APIRouter(
    prefix="/bookings",
    tags=["Booking Management"]
)


# 1. Create Booking
@router.post("/", response_model=BookingResponse, status_code=201)
def create_booking(
    booking_data: BookingCreate,
    db: Session = Depends(get_db)
):

    # Check Guest
    guest = db.query(Guest).filter(
        Guest.id == booking_data.guest_id
    ).first()

    if not guest:
        raise HTTPException(
            status_code=404,
            detail="Guest not found"
        )

    # Check Room
    room = db.query(Room).filter(
        Room.id == booking_data.room_id
    ).first()

    if not room:
        raise HTTPException(
            status_code=404,
            detail="Room not found"
        )

    # Validate Booking Dates
    if booking_data.check_in_date < date.today():
        raise HTTPException(
            status_code=400,
            detail="Check-in date cannot be in the past"
        )

    if booking_data.check_out_date <= booking_data.check_in_date:
        raise HTTPException(
            status_code=400,
            detail="Check-out date must be after check-in date"
        )

    # Check Room Availability
    if not room.is_available:
        raise HTTPException(
            status_code=400,
            detail="Room is currently unavailable"
        )

    # Create Booking Object
    new_booking = Booking(
        guest_id=booking_data.guest_id,
        room_id=booking_data.room_id,
        check_in_date=booking_data.check_in_date,
        check_out_date=booking_data.check_out_date,
        total_amount=booking_data.total_amount,
        booking_status="Confirmed"
    )

    try:
        db.add(new_booking)
        db.commit()
        db.refresh(new_booking)

        return new_booking

    except Exception:
        db.rollback()
        raise
