
from pydantic import (
    BaseModel,
    ConfigDict,
    EmailStr,
    Field
)
from datetime import date, datetime
from decimal import Decimal


class StaffCreate(BaseModel):

    employee_id: str = Field(
        min_length=2,
        max_length=30
    )

    full_name: str = Field(
        min_length=2,
        max_length=100
    )

    email: EmailStr

    phone_number: str = Field(
        min_length=7,
        max_length=20
    )

    department: str = Field(
        min_length=2,
        max_length=100
    )

    designation: str = Field(
        min_length=2,
        max_length=100
    )

    joining_date: date

    salary: Decimal = Field(
        gt=0,
        max_digits=10,
        decimal_places=2
    )


class StaffUpdate(BaseModel):

    full_name: str | None = Field(
        default=None,
        min_length=2,
        max_length=100
    )

    email: EmailStr | None = None

    phone_number: str | None = Field(
        default=None,
        min_length=7,
        max_length=20
    )

    department: str | None = Field(
        default=None,
        min_length=2,
        max_length=100
    )

    designation: str | None = Field(
        default=None,
        min_length=2,
        max_length=100
    )

    joining_date: date | None = None

    salary: Decimal | None = Field(
        default=None,
        gt=0,
        max_digits=10,
        decimal_places=2
    )


class StaffResponse(BaseModel):

    id: int
    employee_id: str
    full_name: str
    email: EmailStr
    phone_number: str
    department: str
    designation: str
    joining_date: date
    salary: Decimal
    is_active: bool
    created_at: datetime

    model_config = ConfigDict(from_attributes=True)
