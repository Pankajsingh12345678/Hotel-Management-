
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.database import get_db
from app.security import get_current_admin
from app.models.role import Role
from app.models.permission import Permission
from app.schemas.permission import PermissionResponse


router = APIRouter(
    prefix="/roles",
    tags=["Role-Permission Management"]
)


# 1. ASSIGN PERMISSION TO ROLE - ADMIN ONLY
@router.post("/{role_id}/permissions/{permission_id}")
def assign_permission(
    role_id: int,
    permission_id: int,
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

    permission = db.query(Permission).filter(
        Permission.id == permission_id
    ).first()

    if not permission:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Permission not found"
        )

    if not role.is_active:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Cannot assign permission to an inactive role"
        )

    if not permission.is_active:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Cannot assign an inactive permission"
        )

    if permission in role.permissions:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="Permission is already assigned to this role"
        )

    try:
        role.permissions.append(permission)
        db.commit()

        return {
            "message": "Permission assigned successfully",
            "role_id": role_id,
            "permission_id": permission_id
        }

    except Exception:
        db.rollback()
        raise


# 2. GET ALL PERMISSIONS ASSIGNED TO A ROLE - ADMIN ONLY
@router.get(
    "/{role_id}/permissions",
    response_model=list[PermissionResponse]
)
def get_role_permissions(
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

    return role.permissions


# 3. REMOVE PERMISSION FROM A ROLE - ADMIN ONLY
@router.delete("/{role_id}/permissions/{permission_id}")
def remove_permission(
    role_id: int,
    permission_id: int,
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

    permission = db.query(Permission).filter(
        Permission.id == permission_id
    ).first()

    if not permission:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Permission not found"
        )

    if permission not in role.permissions:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="This permission is not assigned to the role"
        )

    try:
        role.permissions.remove(permission)
        db.commit()

        return {
            "message": "Permission removed successfully",
            "role_id": role_id,
            "permission_id": permission_id
        }

    except Exception:
        db.rollback()
        raise


# 4. GET ALL ROLES HAVING A PARTICULAR PERMISSION - ADMIN ONLY
@router.get("/permissions/{permission_id}/roles")
def get_permission_roles(
    permission_id: int,
    db: Session = Depends(get_db),
    current_user=Depends(get_current_admin)
):
    permission = db.query(Permission).filter(
        Permission.id == permission_id
    ).first()

    if not permission:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Permission not found"
        )

    return [
        {
            "id": role.id,
            "role_name": role.role_name,
            "is_active": role.is_active
        }
        for role in permission.roles
    ]
