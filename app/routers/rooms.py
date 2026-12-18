
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.database import get_db

from app.models.user import User
from app.models.room import Room

from app.schemas.room import (
    RoomCreate,
    RoomUpdate,
    RoomResponse
)

from app.security import get_current_user


router = APIRouter(
    prefix="/rooms",
    tags=["Rooms"]
)


# ==========================================
# 1. CREATE NEW ROOM
# ==========================================

@router.post(
    "/",
    response_model=RoomResponse,
    status_code=status.HTTP_201_CREATED
)
def create_room(
    room_data: RoomCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):

    existing_room = db.query(Room).filter(
        Room.room_number == room_data.room_number
    ).first()

    if existing_room:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Room number already exists"
        )

    new_room = Room(
        room_number=room_data.room_number,
        room_type=room_data.room_type,
        price_per_night=room_data.price_per_night,
        capacity=room_data.capacity,
        description=room_data.description
    )

    db.add(new_room)
    db.commit()
    db.refresh(new_room)

    return new_room


# ==========================================
# 2. GET ALL ROOMS
# ==========================================

@router.get(
    "/",
    response_model=list[RoomResponse]
)
def get_rooms(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):

    rooms = db.query(Room).all()

    return rooms


# ==========================================
# 3. GET SINGLE ROOM
# ==========================================

@router.get(
    "/{room_id}",
    response_model=RoomResponse
)
def get_room(
    room_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):

    room = db.query(Room).filter(
        Room.id == room_id
    ).first()

    if room is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Room not found"
        )

    return room


# ==========================================
# 4. UPDATE ROOM
# ==========================================

@router.put(
    "/{room_id}",
    response_model=RoomResponse
)
def update_room(
    room_id: int,
    room_data: RoomUpdate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):

    room = db.query(Room).filter(
        Room.id == room_id
    ).first()

    if room is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Room not found"
        )

    update_data = room_data.model_dump(
        exclude_unset=True
    )

    if "room_number" in update_data:

        existing_room = db.query(Room).filter(
            Room.room_number == update_data["room_number"],
            Room.id != room_id
        ).first()

        if existing_room:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Room number already exists"
            )

    for key, value in update_data.items():
        setattr(room, key, value)

    db.commit()
    db.refresh(room)

    return room


# ==========================================
# 5. DELETE ROOM
# ==========================================

@router.delete(
    "/{room_id}",
    status_code=status.HTTP_200_OK
)
def delete_room(
    room_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):

    room = db.query(Room).filter(
        Room.id == room_id
    ).first()

    if room is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Room not found"
        )

    db.delete(room)
    db.commit()

    return {
        "message": "Room deleted successfully",
        "room_id": room_id
    }


# ==========================================
# 6. GET AVAILABLE ROOMS
# ==========================================

@router.get(
    "/available/list",
    response_model=list[RoomResponse]
)
def get_available_rooms(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):

    available_rooms = db.query(Room).filter(
        Room.is_available.is_(True)
    ).all()

    return available_rooms


# ==========================================
# 7. UPDATE ROOM AVAILABILITY
# ==========================================

@router.patch(
    "/{room_id}/availability",
    response_model=RoomResponse
)
def update_room_availability(
    room_id: int,
    is_available: bool,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):

    room = db.query(Room).filter(
        Room.id == room_id
    ).first()

    if room is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Room not found"
        )

    room.is_available = is_available

    db.commit()
    db.refresh(room)

    return room
