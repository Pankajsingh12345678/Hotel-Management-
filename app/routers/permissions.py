
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.database import get_db
from app.security import get_current_user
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


# 1. CREATE PERMISSION
@router.post(
    "/",
    response_model=PermissionResponse,
    status_code=status.HTTP_201_CREATED
)
def create_permission(
    permission_data: PermissionCreate,
    db: Session = Depends(get_db),
    current_user=Depends(get_current_user)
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

    db.add(new_permission)
    db.commit()
    db.refresh(new_permission)

    return new_permission


# 2. GET ALL PERMISSIONS
@router.get("/", response_model=list[PermissionResponse])
def get_all_permissions(
    db: Session = Depends(get_db),
    current_user=Depends(get_current_user)
):
    permissions = db.query(Permission).order_by(
        Permission.id.asc()
    ).all()

    return permissions


# 3. GET PERMISSION BY ID
@router.get(
    "/{permission_id}",
    response_model=PermissionResponse
)
def get_permission_by_id(
    permission_id: int,
    db: Session = Depends(get_db),
    current_user=Depends(get_current_user)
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


# 4. UPDATE PERMISSION
@router.put(
    "/{permission_id}",
    response_model=PermissionResponse
)
def update_permission(
    permission_id: int,
    permission_data: PermissionUpdate,
    db: Session = Depends(get_db),
    current_user=Depends(get_current_user)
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

    db.commit()
    db.refresh(permission)

    return permission


# 5. DELETE PERMISSION
@router.delete("/{permission_id}")
def delete_permission(
    permission_id: int,
    db: Session = Depends(get_db),
    current_user=Depends(get_current_user)
):
    permission = db.query(Permission).filter(
        Permission.id == permission_id
    ).first()

    if not permission:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Permission not found"
        )

    db.delete(permission)
    db.commit()

    return {
        "message": "Permission deleted successfully",
        "permission_id": permission_id
    }
