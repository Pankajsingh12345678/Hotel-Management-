
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.database import get_db
from app.security import get_current_user
from app.models.role import Role
from app.models.user import User
from app.schemas.role import RoleCreate, RoleUpdate, RoleResponse


router = APIRouter(
    prefix="/roles",
    tags=["Role Management"]
)


# 1. CREATE ROLE
@router.post(
    "/",
    response_model=RoleResponse,
    status_code=status.HTTP_201_CREATED
)
def create_role(
    role_data: RoleCreate,
    db: Session = Depends(get_db),
    current_user=Depends(get_current_user)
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

    db.add(new_role)
    db.commit()
    db.refresh(new_role)

    return new_role


# 2. GET ALL ROLES
@router.get("/", response_model=list[RoleResponse])
def get_all_roles(
    db: Session = Depends(get_db),
    current_user=Depends(get_current_user)
):
    roles = db.query(Role).order_by(Role.id.asc()).all()
    return roles


# 3. GET ROLE BY ID
@router.get("/{role_id}", response_model=RoleResponse)
def get_role_by_id(
    role_id: int,
    db: Session = Depends(get_db),
    current_user=Depends(get_current_user)
):
    role = db.query(Role).filter(Role.id == role_id).first()

    if not role:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Role not found"
        )

    return role


# 4. UPDATE ROLE
@router.put("/{role_id}", response_model=RoleResponse)
def update_role(
    role_id: int,
    role_data: RoleUpdate,
    db: Session = Depends(get_db),
    current_user=Depends(get_current_user)
):
    role = db.query(Role).filter(Role.id == role_id).first()

    if not role:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Role not found"
        )

    update_data = role_data.model_dump(exclude_unset=True)

    if "role_name" in update_data and update_data["role_name"] is not None:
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

    db.commit()
    db.refresh(role)

    return role


# 5. DELETE ROLE
@router.delete("/{role_id}")
def delete_role(
    role_id: int,
    db: Session = Depends(get_db),
    current_user=Depends(get_current_user)
):
    role = db.query(Role).filter(Role.id == role_id).first()

    if not role:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Role not found"
        )

    # Prevent deletion if any user is assigned this role
    assigned_user = db.query(User).filter(
        User.role_id == role_id
    ).first()

    if assigned_user:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Cannot delete this role because users are assigned to it"
        )

    db.delete(role)
    db.commit()

    return {
        "message": "Role deleted successfully",
        "role_id": role_id
    }
