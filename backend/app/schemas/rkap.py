"""Pydantic schemas for RKAP and RKAPItem endpoints."""
from datetime import date
from decimal import Decimal
from uuid import UUID

from pydantic import Field

from app.models.enums import ApprovalStatus
from app.schemas.base import BaseSchema, IDSchema, TimestampSchema
from app.schemas.user import UserSummary


# ── RKAP ─────────────────────────────────────────────────────────────────────

class RKAPBase(BaseSchema):
    year: int = Field(..., ge=2020, le=2099, description="Tahun anggaran")
    title: str = Field(..., max_length=200)
    description: str | None = None
    total_budget: Decimal = Field(default=Decimal("0"), ge=0)


class RKAPCreate(RKAPBase):
    pass


class RKAPUpdate(BaseSchema):
    title: str | None = None
    description: str | None = None
    total_budget: Decimal | None = Field(default=None, ge=0)
    status: ApprovalStatus | None = None


class RKAPResponse(RKAPBase, IDSchema, TimestampSchema):
    status: ApprovalStatus
    approved_at: date | None = None
    approved_by: UserSummary | None = None
    item_count: int = 0


# ── RKAP Item ─────────────────────────────────────────────────────────────────

class RKAPItemCreate(BaseSchema):
    division_id: UUID
    activity_name: str = Field(..., max_length=300)
    budget_planned: Decimal = Field(..., ge=0)
    budget_realized: Decimal = Field(default=Decimal("0"), ge=0)
    q1_target: Decimal | None = None
    q2_target: Decimal | None = None
    q3_target: Decimal | None = None
    q4_target: Decimal | None = None
    notes: str | None = None


class RKAPItemUpdate(BaseSchema):
    activity_name: str | None = None
    budget_planned: Decimal | None = Field(default=None, ge=0)
    budget_realized: Decimal | None = Field(default=None, ge=0)
    q1_target: Decimal | None = None
    q2_target: Decimal | None = None
    q3_target: Decimal | None = None
    q4_target: Decimal | None = None
    notes: str | None = None


class RKAPItemResponse(IDSchema, TimestampSchema):
    rkap_id: UUID
    division_id: UUID
    activity_name: str
    budget_planned: Decimal
    budget_realized: Decimal
    q1_target: Decimal | None = None
    q2_target: Decimal | None = None
    q3_target: Decimal | None = None
    q4_target: Decimal | None = None
    notes: str | None = None
    absorption_pct: Decimal = Decimal("0")
