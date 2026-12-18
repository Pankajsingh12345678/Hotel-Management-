
from datetime import datetime, timedelta, timezone

from fastapi import Depends, HTTPException, status
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from jose import jwt, JWTError
from pwdlib import PasswordHash

from app.database import settings, get_db
from app.models.user import User


password_hash = PasswordHash.recommended()

bearer_scheme = HTTPBearer(auto_error=False)


# PASSWORD HASHING

def hash_password(password: str) -> str:
    return password_hash.hash(password)


def verify_password(
    plain_password: str,
    hashed_password: str
) -> bool:
    return password_hash.verify(
        plain_password,
        hashed_password
    )


# JWT TOKEN GENERATION

def create_access_token(data: dict) -> str:
    to_encode = data.copy()

    expire = datetime.now(timezone.utc) + timedelta(
        minutes=settings.ACCESS_TOKEN_EXPIRE_MINUTES
    )

    to_encode.update({"exp": expire})

    return jwt.encode(
        to_encode,
        settings.SECRET_KEY,
        algorithm=settings.ALGORITHM
    )


# JWT TOKEN VERIFICATION

def get_current_user(
    credentials: HTTPAuthorizationCredentials = Depends(bearer_scheme),
    db=Depends(get_db)
):
    if credentials is None:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Authentication token is missing"
        )

    token = credentials.credentials

    try:
        payload = jwt.decode(
            token,
            settings.SECRET_KEY,
            algorithms=[settings.ALGORITHM]
        )

        user_id = int(payload.get("sub"))

    except (JWTError, ValueError, TypeError):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid or expired token"
        )

    user = db.query(User).filter(
        User.id == user_id
    ).first()

    if user is None or not user.is_active:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="User not found or inactive"
        )

    return user


# ADMIN-ONLY ACCESS

def get_current_admin(
    current_user: User = Depends(get_current_user)
):
    assigned_role = current_user.assigned_role

    if assigned_role and assigned_role.is_active:
        if assigned_role.role_name.lower() == "admin":
            return current_user

    # Legacy Admin fallback
    if assigned_role is None and current_user.role:
        if current_user.role.lower() == "admin":
            return current_user

    raise HTTPException(
        status_code=status.HTTP_403_FORBIDDEN,
        detail="Admin access required"
    )


# PERMISSION-BASED ACCESS CONTROL

def require_permission(permission_name: str):

    def permission_checker(
        current_user: User = Depends(get_current_user)
    ):
        assigned_role = current_user.assigned_role

        if assigned_role is None or not assigned_role.is_active:

            if assigned_role is None and current_user.role:
                if current_user.role.lower() == "admin":
                    return current_user

            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="No active role assigned to this user"
            )

        # Admin has full access
        if assigned_role.role_name.lower() == "admin":
            return current_user

        # Check assigned permissions
        has_permission = any(
            permission.permission_name == permission_name
            and permission.is_active
            for permission in assigned_role.permissions
        )

        if not has_permission:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail=f"Permission denied: {permission_name}"
            )

        return current_user

    return permission_checker
