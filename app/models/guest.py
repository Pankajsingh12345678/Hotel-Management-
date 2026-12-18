
from sqlalchemy import Column, Integer, String, DateTime
from sqlalchemy.sql import func

from app.database import Base


class Guest(Base):

    __tablename__ = "guests"

    # Primary Key
    id = Column(
        Integer,
        primary_key=True,
        index=True
    )

    # Guest Personal Details
    full_name = Column(
        String(100),
        nullable=False
    )

    # Contact Details
    email = Column(
        String(255),
        unique=True,
        index=True,
        nullable=False
    )

    phone_number = Column(
        String(20),
        unique=True,
        nullable=False
    )

    # Address
    address = Column(
        String(500),
        nullable=True
    )

    # Identity Details
    id_proof_type = Column(
        String(50),
        nullable=True
    )

    id_proof_number = Column(
        String(100),
        nullable=True
    )

    # Record Creation Date
    created_at = Column(
        DateTime(timezone=True),
        server_default=func.now()
    )
