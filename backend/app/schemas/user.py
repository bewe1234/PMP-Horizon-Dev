from uuid import UUID

from pydantic import EmailStr, Field

from app.models.enums import UserRole
from app.schemas.base import BaseSchema, IDSchema, TimestampSchema


class UserBase(BaseSchema):
    employee_id: str = Field(..., max_length=20)
    full_name: str = Field(..., max_length=200)
    email: EmailStr
    role: UserRole = UserRole.EMPLOYEE
    phone: str | None = None
    division_id: UUID | None = None
    position_id: UUID | None = None
    manager_id: UUID | None = None


class UserCreate(UserBase):
    password: str = Field(..., min_length=8)


class UserUpdate(BaseSchema):
    full_name: str | None = None
    email: EmailStr | None = None
    role: UserRole | None = None
    phone: str | None = None
    division_id: UUID | None = None
    position_id: UUID | None = None
    manager_id: UUID | None = None
    is_active: bool | None = None


class UserResponse(UserBase, IDSchema, TimestampSchema):
    is_active: bool
    avatar_url: str | None = None


class UserSummary(BaseSchema):
    """Ringkas untuk embed di response lain."""
    id: UUID
    employee_id: str
    full_name: str
    email: str


# Auth
class LoginRequest(BaseSchema):
    email: EmailStr
    password: str


class TokenResponse(BaseSchema):
    access_token: str
    token_type: str = "bearer"
    expires_in: int


class PasswordChangeRequest(BaseSchema):
    current_password: str
    new_password: str = Field(..., min_length=8)


# Division
class DivisionBase(BaseSchema):
    name: str = Field(..., max_length=100)
    code: str = Field(..., max_length=20)
    description: str | None = None
    parent_id: UUID | None = None


class DivisionCreate(DivisionBase):
    pass


class DivisionUpdate(BaseSchema):
    name: str | None = None
    description: str | None = None
    parent_id: UUID | None = None


class DivisionResponse(DivisionBase, IDSchema, TimestampSchema):
    pass


# Position
class PositionBase(BaseSchema):
    title: str = Field(..., max_length=150)
    code: str = Field(..., max_length=30)
    level: int = Field(default=1, ge=1, le=10)
    division_id: UUID


class PositionCreate(PositionBase):
    pass


class PositionUpdate(BaseSchema):
    title: str | None = None
    level: int | None = None
    division_id: UUID | None = None


class PositionResponse(PositionBase, IDSchema, TimestampSchema):
    pass
