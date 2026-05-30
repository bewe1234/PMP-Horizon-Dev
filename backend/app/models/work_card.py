"""
Model: WorkCard
Kartu tugas utama yang merupakan unit eksekusi dari KPI.
"""
import uuid
from datetime import datetime
from decimal import Decimal
from typing import TYPE_CHECKING

from sqlalchemy import DateTime, ForeignKey, Integer, Numeric, String, Text
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db.session import Base
from app.models.mixins import AuditMixin, SoftDeleteMixin
from app.models.enums import (
    WorkCardStatus, WorkCardPriority, SLAStatus, ApprovalStatus, ProjectType
)

if TYPE_CHECKING:
    from app.models.user import User
    from app.models.kpi import KPIScore, KPIIndicator
    from app.models.approval import ApprovalFlow
    from app.models.dependency import WorkCardDependency


class WorkCard(Base, AuditMixin, SoftDeleteMixin):
    """
    WorkCard adalah unit kerja terkecil yang assignable.
    Setiap WorkCard terikat ke KPI indicator tertentu.
    """
    __tablename__ = "work_cards"

    # Identitas
    card_number: Mapped[str] = mapped_column(String(30), nullable=False, unique=True, index=True)
    title: Mapped[str] = mapped_column(String(300), nullable=False)
    description: Mapped[str | None] = mapped_column(Text, nullable=True)
    priority: Mapped[WorkCardPriority] = mapped_column(nullable=False, default=WorkCardPriority.MEDIUM)
    status: Mapped[WorkCardStatus] = mapped_column(nullable=False, default=WorkCardStatus.DRAFT, index=True)

    # Klasifikasi proyek PT Pindad (PSN / PMN / Team Leader)
    project_type: Mapped[ProjectType | None] = mapped_column(
        nullable=True, index=True, comment="PSN=Proyek Strategis Nasional, PMN=Penyertaan Modal Negara, TEAM_LEADER=dipimpin Team Leader"
    )

    # Timeline & SLA
    planned_start: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False)
    planned_end: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False)
    actual_start: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)
    actual_end: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)
    sla_status: Mapped[SLAStatus] = mapped_column(nullable=False, default=SLAStatus.ON_TRACK)
    sla_escalation_level: Mapped[int] = mapped_column(Integer, default=0)

    # Progress
    progress_pct: Mapped[int] = mapped_column(Integer, default=0)  # 0-100

    # KPI linkage
    kpi_indicator_id: Mapped[uuid.UUID | None] = mapped_column(
        UUID(as_uuid=True), ForeignKey("kpi_indicators.id"), nullable=True, index=True
    )
    kpi_score_id: Mapped[uuid.UUID | None] = mapped_column(
        UUID(as_uuid=True), ForeignKey("kpi_scores.id"), nullable=True
    )
    kpi_contribution_weight: Mapped[Decimal | None] = mapped_column(Numeric(5, 2), nullable=True)

    # Assignment
    assignee_id: Mapped[uuid.UUID | None] = mapped_column(
        UUID(as_uuid=True), ForeignKey("users.id"), nullable=True, index=True
    )
    created_by_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), ForeignKey("users.id"), nullable=False
    )

    # Parent task (hierarki tugas)
    parent_id: Mapped[uuid.UUID | None] = mapped_column(
        UUID(as_uuid=True), ForeignKey("work_cards.id"), nullable=True
    )

    # Approval state
    approval_status: Mapped[ApprovalStatus] = mapped_column(
        nullable=False, default=ApprovalStatus.PENDING
    )

    # Output / deliverable
    output_description: Mapped[str | None] = mapped_column(Text, nullable=True)
    output_url: Mapped[str | None] = mapped_column(String(500), nullable=True)

    # Relationships
    assignee: Mapped["User | None"] = relationship(
        "User", foreign_keys=[assignee_id], back_populates="assigned_work_cards"
    )
    created_by: Mapped["User"] = relationship(
        "User", foreign_keys=[created_by_id], back_populates="created_work_cards"
    )
    kpi_indicator: Mapped["KPIIndicator | None"] = relationship("KPIIndicator")
    kpi_score: Mapped["KPIScore | None"] = relationship("KPIScore", back_populates="work_cards")

    parent: Mapped["WorkCard | None"] = relationship(
        "WorkCard", remote_side="WorkCard.id", back_populates="sub_tasks"
    )
    sub_tasks: Mapped[list["WorkCard"]] = relationship("WorkCard", back_populates="parent")

    approval_flows: Mapped[list["ApprovalFlow"]] = relationship("ApprovalFlow", back_populates="work_card")

    # Dependency edges (sebagai predecessor)
    outgoing_deps: Mapped[list["WorkCardDependency"]] = relationship(
        "WorkCardDependency",
        foreign_keys="WorkCardDependency.predecessor_id",
        back_populates="predecessor",
    )
    # Dependency edges (sebagai successor)
    incoming_deps: Mapped[list["WorkCardDependency"]] = relationship(
        "WorkCardDependency",
        foreign_keys="WorkCardDependency.successor_id",
        back_populates="successor",
    )

    comments: Mapped[list["WorkCardComment"]] = relationship("WorkCardComment", back_populates="work_card")

    def __repr__(self) -> str:
        return f"<WorkCard {self.card_number}: {self.title[:40]}>"


class WorkCardComment(Base, AuditMixin):
    __tablename__ = "work_card_comments"

    work_card_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), ForeignKey("work_cards.id"), nullable=False, index=True
    )
    author_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), ForeignKey("users.id"), nullable=False
    )
    content: Mapped[str] = mapped_column(Text, nullable=False)
    parent_comment_id: Mapped[uuid.UUID | None] = mapped_column(
        UUID(as_uuid=True), ForeignKey("work_card_comments.id"), nullable=True
    )

    # Relationships
    work_card: Mapped["WorkCard"] = relationship("WorkCard", back_populates="comments")
    author: Mapped["User"] = relationship("User")
    replies: Mapped[list["WorkCardComment"]] = relationship(
        "WorkCardComment", back_populates="parent_comment"
    )
    parent_comment: Mapped["WorkCardComment | None"] = relationship(
        "WorkCardComment", remote_side="WorkCardComment.id", back_populates="replies"
    )
