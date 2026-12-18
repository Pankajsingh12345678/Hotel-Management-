
from pydantic import BaseModel, ConfigDict, Field
from typing import Optional
from datetime import datetime


class PermissionCreate(BaseModel):
    permission_name: str = Field(min_length=2, max_length=100)
    module_name: str = Field(min_length=2, max_length=100)
    description: Optional[str] = Field(default=None, max_length=255)


class PermissionUpdate(BaseModel):
    permission_name: Optional[str] = Field(
        default=None,
        min_length=2,
        max_length=100
    )
    module_name: Optional[str] = Field(
        default=None,
        min_length=2,
        max_length=100
    )
    description: Optional[str] = Field(default=None, max_length=255)
    is_active: Optional[bool] = None


class PermissionResponse(BaseModel):
    id: int
    permission_name: str
    module_name: str
    description: Optional[str]
    is_active: bool
    created_at: datetime

    model_config = ConfigDict(from_attributes=True)
