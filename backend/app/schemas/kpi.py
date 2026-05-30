from datetime import date
from decimal import Decimal
from uuid import UUID

from pydantic import Field

from app.models.enums import KPIType, KPICategory, KPIPeriod, KPIScoreStatus
from app.schemas.base import BaseSchema, IDSchema, TimestampSchema


class KPIIndicatorBase(BaseSchema):
    code: str = Field(..., max_length=30)
    name: str = Field(..., max_length=200)
    description: str | None = None
    category: KPICategory
    kpi_type: KPIType = KPIType.QUANTITATIVE
    unit: str | None = None
    weight: Decimal = Field(default=Decimal("1.0"), ge=0)
    owner_division_id: UUID | None = None


class KPIIndicatorCreate(KPIIndicatorBase):
    pass


class KPIIndicatorUpdate(BaseSchema):
    name: str | None = None
    description: str | None = None
    weight: Decimal | None = None
    is_active: bool | None = None


class KPIIndicatorResponse(KPIIndicatorBase, IDSchema, TimestampSchema):
    is_active: bool


# Target
class KPITargetBase(BaseSchema):
    indicator_id: UUID
    user_id: UUID | None = None
    division_id: UUID | None = None
    period: KPIPeriod
    period_year: int = Field(..., ge=2020, le=2100)
    period_number: int = Field(..., ge=1, le=12)
    target_value: Decimal
    minimum_value: Decimal | None = None
    stretch_value: Decimal | None = None


class KPITargetCreate(KPITargetBase):
    pass


class KPITargetUpdate(BaseSchema):
    target_value: Decimal | None = None
    minimum_value: Decimal | None = None
    stretch_value: Decimal | None = None


class KPITargetResponse(KPITargetBase, IDSchema, TimestampSchema):
    pass


# Score
class KPIScoreCreate(BaseSchema):
    indicator_id: UUID
    target_id: UUID
    user_id: UUID
    actual_value: Decimal
    evidence_url: str | None = None
    notes: str | None = None
    scored_date: date


class KPIScoreResponse(IDSchema, TimestampSchema):
    indicator_id: UUID
    target_id: UUID
    user_id: UUID
    actual_value: Decimal
    achievement_pct: Decimal
    weighted_score: Decimal
    status: KPIScoreStatus
    evidence_url: str | None = None
    notes: str | None = None
    scored_date: date


# Dashboard / Analytics
class KPIDashboard(BaseSchema):
    user_id: UUID
    period_year: int
    period_number: int
    period: KPIPeriod
    total_indicators: int
    exceed_count: int
    achieve_count: int
    below_count: int
    critical_count: int
    overall_score: Decimal
    scores: list[KPIScoreResponse]
