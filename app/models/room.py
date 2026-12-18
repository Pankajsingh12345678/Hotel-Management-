
from sqlalchemy import Column, Integer, String, Float, Boolean, DateTime
from sqlalchemy.sql import func

from app.database import Base


class Room(Base):
    __tablename__ = "rooms"

    id = Column(Integer, primary_key=True, index=True)

    room_number = Column(String(20), unique=True, nullable=False)

    room_type = Column(String(50), nullable=False)

    price_per_night = Column(Float, nullable=False)

    capacity = Column(Integer, nullable=False)

    description = Column(String(500), nullable=True)

    is_available = Column(Boolean, default=True, nullable=False)

    created_at = Column(
        DateTime(timezone=True),
        server_default=func.now()
    )
