"""
Model: ApprovalFlow, ApprovalStep
Multi-level approval workflow dengan audit trail.
"""
import uuid
from datetime import datetime
from typing import TYPE_CHECKING

from sqlalchemy import DateTime, ForeignKey, Integer, String, Text
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db.session import Base
from app.models.mixins import AuditMixin
from app.models.enums import ApprovalStatus

if TYPE_CHECKING:
    from app.models.user import User
    from app.models.work_card import WorkCard


class ApprovalFlow(Base, AuditMixin):
    """
    Satu instance workflow approval per WorkCard.
    """
    __tablename__ = "approval_flows"

    work_card_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), ForeignKey("work_cards.id"), nullable=False, index=True
    )
    current_step: Mapped[int] = mapped_column(Integer, nullable=False, default=1)
    total_steps: Mapped[int] = mapped_column(Integer, nullable=False, default=1)
    status: Mapped[ApprovalStatus] = mapped_column(nullable=False, default=ApprovalStatus.PENDING)
    initiated_by_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), ForeignKey("users.id"), nullable=False
    )
    completed_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)

    # Audit blockchain hash — SHA256 dari chain of approval steps
    chain_hash: Mapped[str | None] = mapped_column(String(64), nullable=True)

    # Relationships
    work_card: Mapped["WorkCard"] = relationship("WorkCard", back_populates="approval_flows")
    initiated_by: Mapped["User"] = relationship("User")
    steps: Mapped[list["ApprovalStep"]] = relationship(
        "ApprovalStep", back_populates="flow", order_by="ApprovalStep.step_order"
    )

    def __repr__(self) -> str:
        return f"<ApprovalFlow wc={self.work_card_id} step={self.current_step}/{self.total_steps}>"


class ApprovalStep(Base, AuditMixin):
    """
    Satu langkah dalam workflow approval.
    """
    __tablename__ = "approval_steps"

    flow_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), ForeignKey("approval_flows.id"), nullable=False, index=True
    )
    step_order: Mapped[int] = mapped_column(Integer, nullable=False)
    approver_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), ForeignKey("users.id"), nullable=False
    )
    status: Mapped[ApprovalStatus] = mapped_column(nullable=False, default=ApprovalStatus.PENDING)
    action_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)
    notes: Mapped[str | None] = mapped_column(Text, nullable=True)

    # Hash dari step ini — untuk chain integrity
    step_hash: Mapped[str | None] = mapped_column(String(64), nullable=True)
    prev_step_hash: Mapped[str | None] = mapped_column(String(64), nullable=True)

    # Relationships
    flow: Mapped["ApprovalFlow"] = relationship("ApprovalFlow", back_populates="steps")
    approver: Mapped["User"] = relationship("User")

    def __repr__(self) -> str:
        return f"<ApprovalStep flow={self.flow_id} order={self.step_order} status={self.status}>"
