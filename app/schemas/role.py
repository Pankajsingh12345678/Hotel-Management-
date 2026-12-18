
from pydantic import BaseModel, ConfigDict, Field
from typing import Optional
from datetime import datetime


class RoleCreate(BaseModel):
    role_name: str = Field(min_length=2, max_length=50)
    description: Optional[str] = Field(default=None, max_length=255)


class RoleUpdate(BaseModel):
    role_name: Optional[str] = Field(
        default=None,
        min_length=2,
        max_length=50
    )
    description: Optional[str] = Field(default=None, max_length=255)
    is_active: Optional[bool] = None


class RoleResponse(BaseModel):
    id: int
    role_name: str
    description: Optional[str]
    is_active: bool
    created_at: datetime

    model_config = ConfigDict(from_attributes=True)
