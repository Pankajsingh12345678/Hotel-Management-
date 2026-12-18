
from fastapi import APIRouter, Depends, HTTPException, status
from pydantic import BaseModel, Field
from sqlalchemy.orm import Session

from app.database import get_db
from app.security import get_current_admin
from app.models.user import User
from app.models.role import Role


router = APIRouter(
    prefix="/users",
    tags=["User Role Management"]
)


class UserRoleAssign(BaseModel):
    role_id: int = Field(gt=0)


# 1. ASSIGN OR UPDATE USER ROLE - ADMIN ONLY
@router.patch("/{user_id}/role")
def assign_user_role(
    user_id: int,
    role_data: UserRoleAssign,
    db: Session = Depends(get_db),
    current_admin: User = Depends(get_current_admin)
):
    user = db.query(User).filter(
        User.id == user_id
    ).first()

    if not user:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="User not found"
        )

    role = db.query(Role).filter(
        Role.id == role_data.role_id
    ).first()

    if not role:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Role not found"
        )

    if not role.is_active:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Cannot assign an inactive role"
        )

    try:
        user.role_id = role.id
        user.role = role.role_name.lower()

        db.commit()
        db.refresh(user)

        return {
            "message": "User role assigned successfully",
            "user_id": user.id,
            "role_id": role.id,
            "role_name": role.role_name
        }

    except Exception:
        db.rollback()
        raise


# 2. GET USER ROLE - ADMIN ONLY
@router.get("/{user_id}/role")
def get_user_role(
    user_id: int,
    db: Session = Depends(get_db),
    current_admin: User = Depends(get_current_admin)
):
    user = db.query(User).filter(
        User.id == user_id
    ).first()

    if not user:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="User not found"
        )

    return {
        "user_id": user.id,
        "full_name": user.full_name,
        "email": user.email,
        "role_id": user.role_id,
        "role_name": (
            user.assigned_role.role_name
            if user.assigned_role
            else user.role
        )
    }


# 3. GET ALL USERS WITH THEIR ROLES - ADMIN ONLY
@router.get("/roles/list")
def get_users_with_roles(
    db: Session = Depends(get_db),
    current_admin: User = Depends(get_current_admin)
):
    users = db.query(User).order_by(
        User.id.asc()
    ).all()

    return [
        {
            "user_id": user.id,
            "full_name": user.full_name,
            "email": user.email,
            "role_id": user.role_id,
            "role_name": (
                user.assigned_role.role_name
                if user.assigned_role
                else user.role
            ),
            "is_active": user.is_active
        }
        for user in users
    ]
