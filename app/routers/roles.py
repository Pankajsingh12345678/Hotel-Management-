
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.database import get_db
from app.security import get_current_admin
from app.models.role import Role
from app.models.user import User
from app.schemas.role import RoleCreate, RoleUpdate, RoleResponse


router = APIRouter(
    prefix="/roles",
    tags=["Role Management"]
)


# 1. CREATE ROLE - ADMIN ONLY
@router.post(
    "/",
    response_model=RoleResponse,
    status_code=status.HTTP_201_CREATED
)
def create_role(
    role_data: RoleCreate,
    db: Session = Depends(get_db),
    current_user=Depends(get_current_admin)
):
    existing_role = db.query(Role).filter(
        Role.role_name.ilike(role_data.role_name)
    ).first()

    if existing_role:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="Role already exists"
        )

    new_role = Role(
        role_name=role_data.role_name,
        description=role_data.description
    )

    try:
        db.add(new_role)
        db.commit()
        db.refresh(new_role)

        return new_role

    except Exception:
        db.rollback()
        raise


# 2. GET ALL ROLES - ADMIN ONLY
@router.get("/", response_model=list[RoleResponse])
def get_all_roles(
    db: Session = Depends(get_db),
    current_user=Depends(get_current_admin)
):
    return db.query(Role).order_by(
        Role.id.asc()
    ).all()


# 3. GET ROLE BY ID - ADMIN ONLY
@router.get("/{role_id}", response_model=RoleResponse)
def get_role_by_id(
    role_id: int,
    db: Session = Depends(get_db),
    current_user=Depends(get_current_admin)
):
    role = db.query(Role).filter(
        Role.id == role_id
    ).first()

    if not role:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Role not found"
        )

    return role


# 4. UPDATE ROLE - ADMIN ONLY
@router.put("/{role_id}", response_model=RoleResponse)
def update_role(
    role_id: int,
    role_data: RoleUpdate,
    db: Session = Depends(get_db),
    current_user=Depends(get_current_admin)
):
    role = db.query(Role).filter(
        Role.id == role_id
    ).first()

    if not role:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Role not found"
        )

    update_data = role_data.model_dump(
        exclude_unset=True
    )

    if (
        "role_name" in update_data
        and update_data["role_name"] is not None
    ):
        existing_role = db.query(Role).filter(
            Role.role_name.ilike(update_data["role_name"]),
            Role.id != role_id
        ).first()

        if existing_role:
            raise HTTPException(
                status_code=status.HTTP_409_CONFLICT,
                detail="Another role with this name already exists"
            )

    for key, value in update_data.items():
        setattr(role, key, value)

    try:
        db.commit()
        db.refresh(role)

        return role

    except Exception:
        db.rollback()
        raise


# 5. DELETE ROLE - ADMIN ONLY
@router.delete("/{role_id}")
def delete_role(
    role_id: int,
    db: Session = Depends(get_db),
    current_user=Depends(get_current_admin)
):
    role = db.query(Role).filter(
        Role.id == role_id
    ).first()

    if not role:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Role not found"
        )

    assigned_user = db.query(User).filter(
        User.role_id == role_id
    ).first()

    if assigned_user:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Cannot delete this role because users are assigned to it"
        )

    try:
        db.delete(role)
        db.commit()

        return {
            "message": "Role deleted successfully",
            "role_id": role_id
        }

    except Exception:
        db.rollback()
        raise
