
from pydantic import (
    BaseModel,
    ConfigDict,
    EmailStr,
    Field
)

from datetime import datetime
from typing import Optional


# ==========================================
# 1. CREATE GUEST SCHEMA
# ==========================================

class GuestCreate(BaseModel):

    full_name: str = Field(
        min_length=2,
        max_length=100
    )

    email: EmailStr

    phone_number: str = Field(
        min_length=7,
        max_length=20
    )

    address: Optional[str] = Field(
        default=None,
        max_length=500
    )

    id_proof_type: Optional[str] = Field(
        default=None,
        max_length=50
    )

    id_proof_number: Optional[str] = Field(
        default=None,
        max_length=100
    )


# ==========================================
# 2. UPDATE GUEST SCHEMA
# ==========================================

class GuestUpdate(BaseModel):

    full_name: Optional[str] = Field(
        default=None,
        min_length=2,
        max_length=100
    )

    email: Optional[EmailStr] = None

    phone_number: Optional[str] = Field(
        default=None,
        min_length=7,
        max_length=20
    )

    address: Optional[str] = Field(
        default=None,
        max_length=500
    )

    id_proof_type: Optional[str] = Field(
        default=None,
        max_length=50
    )

    id_proof_number: Optional[str] = Field(
        default=None,
        max_length=100
    )


# ==========================================
# 3. GUEST RESPONSE SCHEMA
# ==========================================

class GuestResponse(BaseModel):

    id: int
    full_name: str
    email: EmailStr
    phone_number: str
    address: Optional[str]
    id_proof_type: Optional[str]
    id_proof_number: Optional[str]
    created_at: datetime

    model_config = ConfigDict(
        from_attributes=True
    )
