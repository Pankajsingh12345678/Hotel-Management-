
from sqlalchemy import (
    Column,
    Integer,
    String,
    Boolean,
    DateTime,
    ForeignKey
)
from sqlalchemy.sql import func
from sqlalchemy.orm import relationship

from app.database import Base


class User(Base):
    __tablename__ = "users"

    id = Column(Integer, primary_key=True, index=True)

    full_name = Column(String(100), nullable=False)

    email = Column(String(255), unique=True, index=True, nullable=False)

    hashed_password = Column(String(255), nullable=False)

    # Existing field - kept temporarily for backward compatibility
    role = Column(String(50), default="staff", nullable=False)

    # New field - connects User with the roles table
    role_id = Column(
        Integer,
        ForeignKey("roles.id"),
        nullable=True
    )

    # Relationship with Role model
    assigned_role = relationship("Role")

    is_active = Column(Boolean, default=True, nullable=False)

    created_at = Column(
        DateTime(timezone=True),
        server_default=func.now()
    )
