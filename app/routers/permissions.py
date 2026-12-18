
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.database import get_db
from app.security import get_current_admin
from app.models.permission import Permission
from app.schemas.permission import (
    PermissionCreate,
    PermissionUpdate,
    PermissionResponse
)


router = APIRouter(
    prefix="/permissions",
    tags=["Permission Management"]
)


# 1. CREATE PERMISSION - ADMIN ONLY
@router.post(
    "/",
    response_model=PermissionResponse,
    status_code=status.HTTP_201_CREATED
)
def create_permission(
    permission_data: PermissionCreate,
    db: Session = Depends(get_db),
    current_user=Depends(get_current_admin)
):
    existing_permission = db.query(Permission).filter(
        Permission.permission_name.ilike(
            permission_data.permission_name
        )
    ).first()

    if existing_permission:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="Permission already exists"
        )

    new_permission = Permission(
        permission_name=permission_data.permission_name,
        module_name=permission_data.module_name,
        description=permission_data.description
    )

    try:
        db.add(new_permission)
        db.commit()
        db.refresh(new_permission)
        return new_permission

    except Exception:
        db.rollback()
        raise


# 2. GET ALL PERMISSIONS - ADMIN ONLY
@router.get("/", response_model=list[PermissionResponse])
def get_all_permissions(
    db: Session = Depends(get_db),
    current_user=Depends(get_current_admin)
):
    return db.query(Permission).order_by(
        Permission.id.asc()
    ).all()


# 3. GET PERMISSION BY ID - ADMIN ONLY
@router.get(
    "/{permission_id}",
    response_model=PermissionResponse
)
def get_permission_by_id(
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

    return permission


# 4. UPDATE PERMISSION - ADMIN ONLY
@router.put(
    "/{permission_id}",
    response_model=PermissionResponse
)
def update_permission(
    permission_id: int,
    permission_data: PermissionUpdate,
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

    update_data = permission_data.model_dump(
        exclude_unset=True
    )

    if (
        "permission_name" in update_data
        and update_data["permission_name"] is not None
    ):
        existing_permission = db.query(Permission).filter(
            Permission.permission_name.ilike(
                update_data["permission_name"]
            ),
            Permission.id != permission_id
        ).first()

        if existing_permission:
            raise HTTPException(
                status_code=status.HTTP_409_CONFLICT,
                detail="Another permission with this name already exists"
            )

    for key, value in update_data.items():
        setattr(permission, key, value)

    try:
        db.commit()
        db.refresh(permission)
        return permission

    except Exception:
        db.rollback()
        raise


# 5. DELETE PERMISSION - ADMIN ONLY
@router.delete("/{permission_id}")
def delete_permission(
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

    try:
        db.delete(permission)
        db.commit()

        return {
            "message": "Permission deleted successfully",
            "permission_id": permission_id
        }

    except Exception:
        db.rollback()
        raise
