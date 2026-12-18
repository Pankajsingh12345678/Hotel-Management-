from pydantic import BaseModel, ConfigDict, Field
from datetime import datetime
from typing import Optional


# CREATE ROOM SCHEMA

class RoomCreate(BaseModel):

    room_number: str = Field(
        min_length=1,
        max_length=20
    )

    room_type: str = Field(
        min_length=2,
        max_length=50
    )

    price_per_night: float = Field(
        gt=0
    )

    capacity: int = Field(
        gt=0
    )

    description: Optional[str] = Field(
        default=None,
        max_length=500
    )


# UPDATE ROOM SCHEMA

class RoomUpdate(BaseModel):

    room_number: Optional[str] = Field(
        default=None,
        min_length=1,
        max_length=20
    )

    room_type: Optional[str] = Field(
        default=None,
        min_length=2,
        max_length=50
    )

    price_per_night: Optional[float] = Field(
        default=None,
        gt=0
    )

    capacity: Optional[int] = Field(
        default=None,
        gt=0
    )

    description: Optional[str] = Field(
        default=None,
        max_length=500
    )

    is_available: Optional[bool] = None


# ROOM RESPONSE SCHEMA

class RoomResponse(BaseModel):

    id: int
    room_number: str
    room_type: str
    price_per_night: float
    capacity: int
    description: Optional[str]
    is_available: bool
    created_at: datetime

    model_config = ConfigDict(from_attributes=True)