
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.database import get_db
from app.models.guest import Guest
from app.models.user import User

from app.schemas.guest import (
    GuestCreate,
    GuestUpdate,
    GuestResponse
)

from app.security import require_permission


router = APIRouter(
    prefix="/guests",
    tags=["Guest Management"]
)


# 1. CREATE GUEST
@router.post(
    "/",
    response_model=GuestResponse,
    status_code=status.HTTP_201_CREATED
)
def create_guest(
    guest_data: GuestCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(
        require_permission("guests.create")
    )
):
    existing_email = db.query(Guest).filter(
        Guest.email == guest_data.email
    ).first()

    if existing_email:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Email already registered"
        )

    existing_phone = db.query(Guest).filter(
        Guest.phone_number == guest_data.phone_number
    ).first()

    if existing_phone:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Phone number already registered"
        )

    new_guest = Guest(**guest_data.model_dump())

    try:
        db.add(new_guest)
        db.commit()
        db.refresh(new_guest)
        return new_guest

    except Exception:
        db.rollback()
        raise


# 2. GET ALL GUESTS / SEARCH GUESTS
@router.get(
    "/",
    response_model=list[GuestResponse]
)
def get_all_guests(
    search: str | None = None,
    db: Session = Depends(get_db),
    current_user: User = Depends(
        require_permission("guests.view")
    )
):
    query = db.query(Guest)

    if search:
        search_term = f"%{search}%"

        query = query.filter(
            (Guest.full_name.ilike(search_term)) |
            (Guest.email.ilike(search_term)) |
            (Guest.phone_number.ilike(search_term))
        )

    return query.order_by(Guest.id.desc()).all()


# 3. GET GUEST BY ID
@router.get(
    "/{guest_id}",
    response_model=GuestResponse
)
def get_guest(
    guest_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(
        require_permission("guests.view")
    )
):
    guest = db.query(Guest).filter(
        Guest.id == guest_id
    ).first()

    if not guest:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Guest not found"
        )

    return guest


# 4. UPDATE GUEST
@router.put(
    "/{guest_id}",
    response_model=GuestResponse
)
def update_guest(
    guest_id: int,
    guest_data: GuestUpdate,
    db: Session = Depends(get_db),
    current_user: User = Depends(
        require_permission("guests.update")
    )
):
    guest = db.query(Guest).filter(
        Guest.id == guest_id
    ).first()

    if not guest:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Guest not found"
        )

    update_data = guest_data.model_dump(
        exclude_unset=True
    )

    if not update_data:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Please provide at least one field to update"
        )

    if "email" in update_data:
        existing_email = db.query(Guest).filter(
            Guest.email == update_data["email"],
            Guest.id != guest_id
        ).first()

        if existing_email:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Email already registered with another guest"
            )

    if "phone_number" in update_data:
        existing_phone = db.query(Guest).filter(
            Guest.phone_number == update_data["phone_number"],
            Guest.id != guest_id
        ).first()

        if existing_phone:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Phone number already registered with another guest"
            )

    for key, value in update_data.items():
        setattr(guest, key, value)

    try:
        db.commit()
        db.refresh(guest)
        return guest

    except Exception:
        db.rollback()
        raise


# 5. DELETE GUEST
@router.delete("/{guest_id}")
def delete_guest(
    guest_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(
        require_permission("guests.delete")
    )
):
    guest = db.query(Guest).filter(
        Guest.id == guest_id
    ).first()

    if not guest:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Guest not found"
        )

    try:
        db.delete(guest)
        db.commit()

        return {
            "message": "Guest deleted successfully",
            "guest_id": guest_id
        }

    except Exception:
        db.rollback()
        raise
