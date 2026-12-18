
from datetime import date
from decimal import Decimal
from typing import Optional

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.database import get_db
from app.models.booking import Booking
from app.models.guest import Guest
from app.models.room import Room

from app.schemas.booking import (
    BookingCreate,
    BookingUpdate,
    BookingStatusUpdate,
    BookingResponse
)


router = APIRouter(
    prefix="/bookings",
    tags=["Booking Management"]
)


ACTIVE_STATUSES = [
    "Pending",
    "Confirmed",
    "Checked-in"
]


# Helper 1: Get Guest
def get_guest_or_404(guest_id: int, db: Session):

    guest = db.query(Guest).filter(
        Guest.id == guest_id
    ).first()

    if not guest:
        raise HTTPException(
            status_code=404,
            detail="Guest not found"
        )

    return guest


# Helper 2: Get Room
def get_room_or_404(room_id: int, db: Session):

    room = db.query(Room).filter(
        Room.id == room_id
    ).first()

    if not room:
        raise HTTPException(
            status_code=404,
            detail="Room not found"
        )

    return room


# Helper 3: Check Booking Conflict
def check_room_conflict(
    room_id: int,
    check_in_date: date,
    check_out_date: date,
    db: Session,
    exclude_booking_id: Optional[int] = None
):

    query = db.query(Booking).filter(
        Booking.room_id == room_id,
        Booking.booking_status.in_(ACTIVE_STATUSES),
        Booking.check_in_date < check_out_date,
        Booking.check_out_date > check_in_date
    )

    if exclude_booking_id is not None:
        query = query.filter(
            Booking.id != exclude_booking_id
        )

    return query.first()


# Helper 4: Calculate Booking Amount
def calculate_booking_amount(
    room: Room,
    check_in_date: date,
    check_out_date: date
):

    total_nights = (check_out_date - check_in_date).days

    price_per_night = Decimal(
        str(room.price_per_night)
    )

    total_amount = price_per_night * total_nights

    return total_amount


# 1. Create Booking
@router.post(
    "/",
    response_model=BookingResponse,
    status_code=201
)
def create_booking(
    booking_data: BookingCreate,
    db: Session = Depends(get_db)
):

    get_guest_or_404(booking_data.guest_id, db)

    room = get_room_or_404(booking_data.room_id, db)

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

    if not room.is_available:
        raise HTTPException(
            status_code=400,
            detail="Room is currently unavailable"
        )

    conflict = check_room_conflict(
        room_id=booking_data.room_id,
        check_in_date=booking_data.check_in_date,
        check_out_date=booking_data.check_out_date,
        db=db
    )

    if conflict:
        raise HTTPException(
            status_code=400,
            detail="Room is already booked for selected dates"
        )

    # Automatically calculate total amount
    total_amount = calculate_booking_amount(
        room,
        booking_data.check_in_date,
        booking_data.check_out_date
    )

    new_booking = Booking(
        guest_id=booking_data.guest_id,
        room_id=booking_data.room_id,
        check_in_date=booking_data.check_in_date,
        check_out_date=booking_data.check_out_date,
        total_amount=total_amount,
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


# 2. Get All Bookings + Search + Filter
@router.get("/", response_model=list[BookingResponse])
def get_all_bookings(
    search: Optional[str] = None,
    booking_status: Optional[str] = None,
    db: Session = Depends(get_db)
):

    query = db.query(Booking)

    if search:
        if search.isdigit():
            query = query.filter(
                Booking.id == int(search)
            )
        else:
            matching_guests = db.query(Guest.id).filter(
                Guest.full_name.ilike(f"%{search}%")
            ).subquery()

            query = query.filter(
                Booking.guest_id.in_(matching_guests)
            )

    if booking_status:
        query = query.filter(
            Booking.booking_status == booking_status
        )

    return query.order_by(
        Booking.id.desc()
    ).all()


# 3. Check Room Availability
@router.get("/availability/check")
def check_room_availability(
    room_id: int,
    check_in_date: date,
    check_out_date: date,
    db: Session = Depends(get_db)
):

    room = get_room_or_404(room_id, db)

    if check_in_date < date.today():
        raise HTTPException(
            status_code=400,
            detail="Check-in date cannot be in the past"
        )

    if check_out_date <= check_in_date:
        raise HTTPException(
            status_code=400,
            detail="Check-out date must be after check-in date"
        )

    if not room.is_available:
        return {
            "room_id": room_id,
            "available": False,
            "message": "Room is currently unavailable"
        }

    conflict = check_room_conflict(
        room_id=room_id,
        check_in_date=check_in_date,
        check_out_date=check_out_date,
        db=db
    )

    if conflict:
        return {
            "room_id": room_id,
            "available": False,
            "message": "Room is already booked for selected dates"
        }

    return {
        "room_id": room_id,
        "available": True,
        "message": "Room is available for selected dates"
    }


# 4. Get Booking by ID
@router.get(
    "/{booking_id}",
    response_model=BookingResponse
)
def get_booking(
    booking_id: int,
    db: Session = Depends(get_db)
):

    booking = db.query(Booking).filter(
        Booking.id == booking_id
    ).first()

    if not booking:
        raise HTTPException(
            status_code=404,
            detail="Booking not found"
        )

    return booking


# 5. Update Booking
@router.put(
    "/{booking_id}",
    response_model=BookingResponse
)
def update_booking(
    booking_id: int,
    booking_data: BookingUpdate,
    db: Session = Depends(get_db)
):

    booking = db.query(Booking).filter(
        Booking.id == booking_id
    ).first()

    if not booking:
        raise HTTPException(
            status_code=404,
            detail="Booking not found"
        )

    if booking.booking_status in ["Cancelled", "Checked-out"]:
        raise HTTPException(
            status_code=400,
            detail="This booking cannot be updated"
        )

    update_data = booking_data.model_dump(
        exclude_unset=True
    )

    if not update_data:
        raise HTTPException(
            status_code=400,
            detail="Provide at least one field to update"
        )

    new_guest_id = update_data.get(
        "guest_id", booking.guest_id
    )

    new_room_id = update_data.get(
        "room_id", booking.room_id
    )

    new_check_in = update_data.get(
        "check_in_date", booking.check_in_date
    )

    new_check_out = update_data.get(
        "check_out_date", booking.check_out_date
    )

    get_guest_or_404(new_guest_id, db)

    room = get_room_or_404(new_room_id, db)

    if new_check_in < date.today():
        raise HTTPException(
            status_code=400,
            detail="Check-in date cannot be in the past"
        )

    if new_check_out <= new_check_in:
        raise HTTPException(
            status_code=400,
            detail="Check-out date must be after check-in date"
        )

    if not room.is_available:
        raise HTTPException(
            status_code=400,
            detail="Room is currently unavailable"
        )

    conflict = check_room_conflict(
        room_id=new_room_id,
        check_in_date=new_check_in,
        check_out_date=new_check_out,
        db=db,
        exclude_booking_id=booking_id
    )

    if conflict:
        raise HTTPException(
            status_code=400,
            detail="Room is already booked for selected dates"
        )

    # Apply updated fields
    for key, value in update_data.items():
        setattr(booking, key, value)

    # Recalculate amount if room or dates change
    pricing_fields = {
        "room_id",
        "check_in_date",
        "check_out_date"
    }

    if pricing_fields.intersection(update_data.keys()):
        booking.total_amount = calculate_booking_amount(
            room,
            new_check_in,
            new_check_out
        )

    try:
        db.commit()
        db.refresh(booking)

        return booking

    except Exception:
        db.rollback()
        raise


# 6. Update Booking Status
@router.patch(
    "/{booking_id}/status",
    response_model=BookingResponse
)
def update_booking_status(
    booking_id: int,
    status_data: BookingStatusUpdate,
    db: Session = Depends(get_db)
):

    booking = db.query(Booking).filter(
        Booking.id == booking_id
    ).first()

    if not booking:
        raise HTTPException(
            status_code=404,
            detail="Booking not found"
        )

    allowed_transitions = {
        "Pending": ["Confirmed", "Cancelled"],
        "Confirmed": ["Checked-in", "Cancelled"],
        "Checked-in": ["Checked-out"],
        "Checked-out": [],
        "Cancelled": []
    }

    new_status = status_data.booking_status

    if new_status not in allowed_transitions.get(
        booking.booking_status, []
    ):
        raise HTTPException(
            status_code=400,
            detail="Invalid booking status transition"
        )

    try:
        booking.booking_status = new_status

        db.commit()
        db.refresh(booking)

        return booking

    except Exception:
        db.rollback()
        raise


# 7. Cancel Booking
@router.patch(
    "/{booking_id}/cancel",
    response_model=BookingResponse
)
def cancel_booking(
    booking_id: int,
    db: Session = Depends(get_db)
):

    booking = db.query(Booking).filter(
        Booking.id == booking_id
    ).first()

    if not booking:
        raise HTTPException(
            status_code=404,
            detail="Booking not found"
        )

    if booking.booking_status in ["Cancelled", "Checked-out"]:
        raise HTTPException(
            status_code=400,
            detail="Booking cannot be cancelled"
        )

    try:
        booking.booking_status = "Cancelled"

        db.commit()
        db.refresh(booking)

        return booking

    except Exception:
        db.rollback()
        raise
