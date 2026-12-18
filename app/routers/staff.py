
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from sqlalchemy import or_

from app.database import get_db
from app.models.staff import Staff
from app.models.user import User
from app.security import require_permission

from app.schemas.staff import (
    StaffCreate,
    StaffUpdate,
    StaffResponse
)


router = APIRouter(
    prefix="/staff",
    tags=["Staff Management"]
)


# 1. Create Staff Member
@router.post(
    "/",
    response_model=StaffResponse,
    status_code=201
)
def create_staff(
    staff_data: StaffCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_permission("staff.create"))
):

    existing_staff = db.query(Staff).filter(
        or_(
            Staff.employee_id == staff_data.employee_id,
            Staff.email == staff_data.email,
            Staff.phone_number == staff_data.phone_number
        )
    ).first()

    if existing_staff:
        raise HTTPException(
            status_code=400,
            detail="Employee ID, email or phone number already exists"
        )

    new_staff = Staff(
        employee_id=staff_data.employee_id,
        full_name=staff_data.full_name,
        email=staff_data.email,
        phone_number=staff_data.phone_number,
        department=staff_data.department,
        designation=staff_data.designation,
        joining_date=staff_data.joining_date,
        salary=staff_data.salary,
        is_active=True
    )

    try:
        db.add(new_staff)
        db.commit()
        db.refresh(new_staff)

        return new_staff

    except Exception:
        db.rollback()
        raise


# 2. Get All Staff Members with Search and Filters
@router.get(
    "/",
    response_model=list[StaffResponse]
)
def get_all_staff(
    search: str | None = None,
    department: str | None = None,
    is_active: bool | None = None,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_permission("staff.view"))
):

    query = db.query(Staff)

    if search and search.strip():
        search_term = f"%{search.strip()}%"

        query = query.filter(
            or_(
                Staff.employee_id.ilike(search_term),
                Staff.full_name.ilike(search_term),
                Staff.email.ilike(search_term),
                Staff.phone_number.ilike(search_term),
                Staff.designation.ilike(search_term)
            )
        )

    if department:
        query = query.filter(
            Staff.department.ilike(department.strip())
        )

    if is_active is not None:
        query = query.filter(
            Staff.is_active == is_active
        )

    return query.order_by(
        Staff.id.desc()
    ).all()


# 3. Get Staff Member by ID
@router.get(
    "/{staff_id}",
    response_model=StaffResponse
)
def get_staff(
    staff_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_permission("staff.view"))
):

    staff = db.query(Staff).filter(
        Staff.id == staff_id
    ).first()

    if not staff:
        raise HTTPException(
            status_code=404,
            detail="Staff member not found"
        )

    return staff


# 4. Update Staff Details
@router.put(
    "/{staff_id}",
    response_model=StaffResponse
)
def update_staff(
    staff_id: int,
    staff_data: StaffUpdate,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_permission("staff.update"))
):

    staff = db.query(Staff).filter(
        Staff.id == staff_id
    ).first()

    if not staff:
        raise HTTPException(
            status_code=404,
            detail="Staff member not found"
        )

    update_data = staff_data.model_dump(
        exclude_unset=True
    )

    if not update_data:
        raise HTTPException(
            status_code=400,
            detail="No update data provided"
        )

    for field in ["email", "phone_number"]:
        if field in update_data:
            duplicate = db.query(Staff).filter(
                getattr(Staff, field) == update_data[field],
                Staff.id != staff_id
            ).first()

            if duplicate:
                raise HTTPException(
                    status_code=400,
                    detail=f"{field} already exists"
                )

    for field, value in update_data.items():
        setattr(staff, field, value)

    try:
        db.commit()
        db.refresh(staff)

        return staff

    except Exception:
        db.rollback()
        raise


# 5. Deactivate Staff Member
@router.patch(
    "/{staff_id}/deactivate",
    response_model=StaffResponse
)
def deactivate_staff(
    staff_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_permission("staff.manage"))
):

    staff = db.query(Staff).filter(
        Staff.id == staff_id
    ).first()

    if not staff:
        raise HTTPException(
            status_code=404,
            detail="Staff member not found"
        )

    if not staff.is_active:
        raise HTTPException(
            status_code=400,
            detail="Staff member is already inactive"
        )

    staff.is_active = False

    try:
        db.commit()
        db.refresh(staff)

        return staff

    except Exception:
        db.rollback()
        raise


# 6. Activate Staff Member
@router.patch(
    "/{staff_id}/activate",
    response_model=StaffResponse
)
def activate_staff(
    staff_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_permission("staff.manage"))
):

    staff = db.query(Staff).filter(
        Staff.id == staff_id
    ).first()

    if not staff:
        raise HTTPException(
            status_code=404,
            detail="Staff member not found"
        )

    if staff.is_active:
        raise HTTPException(
            status_code=400,
            detail="Staff member is already active"
        )

    staff.is_active = True

    try:
        db.commit()
        db.refresh(staff)

        return staff

    except Exception:
        db.rollback()
        raise
