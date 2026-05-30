from datetime import datetime
from decimal import Decimal
from uuid import UUID

from pydantic import Field, field_validator

from app.models.enums import WorkCardStatus, WorkCardPriority, SLAStatus, ApprovalStatus, ProjectType
from app.schemas.base import BaseSchema, IDSchema, TimestampSchema
from app.schemas.user import UserSummary


class WorkCardBase(BaseSchema):
    title: str = Field(..., max_length=300)
    description: str | None = None
    priority: WorkCardPriority = WorkCardPriority.MEDIUM
    project_type: ProjectType | None = Field(
        default=None,
        description="Klasifikasi proyek: psn=Proyek Strategis Nasional, pmn=Penyertaan Modal Negara, team_leader=Proyek Team Leader",
    )
    planned_start: datetime
    planned_end: datetime
    kpi_indicator_id: UUID | None = None
    kpi_contribution_weight: Decimal | None = Field(default=None, ge=0, le=100)
    assignee_id: UUID | None = None
    parent_id: UUID | None = None
    output_description: str | None = None

    @field_validator("planned_end")
    @classmethod
    def end_after_start(cls, v: datetime, info) -> datetime:
        if "planned_start" in info.data and v <= info.data["planned_start"]:
            raise ValueError("planned_end harus setelah planned_start")
        return v


class WorkCardCreate(WorkCardBase):
    pass


class WorkCardUpdate(BaseSchema):
    title: str | None = None
    description: str | None = None
    priority: WorkCardPriority | None = None
    project_type: ProjectType | None = None
    status: WorkCardStatus | None = None
    planned_start: datetime | None = None
    planned_end: datetime | None = None
    actual_start: datetime | None = None
    actual_end: datetime | None = None
    progress_pct: int | None = Field(default=None, ge=0, le=100)
    assignee_id: UUID | None = None
    output_description: str | None = None
    output_url: str | None = None


class WorkCardResponse(WorkCardBase, IDSchema, TimestampSchema):
    card_number: str
    status: WorkCardStatus
    sla_status: SLAStatus
    sla_escalation_level: int
    progress_pct: int
    approval_status: ApprovalStatus
    actual_start: datetime | None = None
    actual_end: datetime | None = None
    output_url: str | None = None
    created_by_id: UUID
    assignee: UserSummary | None = None


class WorkCardDetail(WorkCardResponse):
    """Detail lengkap dengan sub_tasks & comments."""
    sub_tasks: list["WorkCardResponse"] = []
    comment_count: int = 0


class WorkCardStatusUpdate(BaseSchema):
    status: WorkCardStatus
    notes: str | None = None


class WorkCardProgressUpdate(BaseSchema):
    progress_pct: int = Field(..., ge=0, le=100)
    notes: str | None = None


# Comment
class CommentCreate(BaseSchema):
    content: str = Field(..., min_length=1)
    parent_comment_id: UUID | None = None


class CommentResponse(IDSchema, TimestampSchema):
    work_card_id: UUID
    author_id: UUID
    content: str
    parent_comment_id: UUID | None = None
