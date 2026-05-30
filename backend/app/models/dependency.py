"""
Model: WorkCardDependency
Dependency graph antar work card (execution engine).
"""
import uuid
from typing import TYPE_CHECKING

from sqlalchemy import ForeignKey, Integer, UniqueConstraint
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db.session import Base
from app.models.mixins import AuditMixin
from app.models.enums import DependencyType

if TYPE_CHECKING:
    from app.models.work_card import WorkCard


class WorkCardDependency(Base, AuditMixin):
    """
    Edge dalam dependency graph.
    predecessor → successor dengan tipe hubungan FS/SS/FF/SF.
    """
    __tablename__ = "work_card_dependencies"
    __table_args__ = (
        UniqueConstraint("predecessor_id", "successor_id", name="uq_dep_pair"),
    )

    predecessor_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), ForeignKey("work_cards.id"), nullable=False, index=True
    )
    successor_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), ForeignKey("work_cards.id"), nullable=False, index=True
    )
    dependency_type: Mapped[DependencyType] = mapped_column(
        nullable=False, default=DependencyType.FINISH_TO_START
    )
    lag_days: Mapped[int] = mapped_column(Integer, nullable=False, default=0)  # delay setelah trigger

    # Relationships
    predecessor: Mapped["WorkCard"] = relationship(
        "WorkCard", foreign_keys=[predecessor_id], back_populates="outgoing_deps"
    )
    successor: Mapped["WorkCard"] = relationship(
        "WorkCard", foreign_keys=[successor_id], back_populates="incoming_deps"
    )

    def __repr__(self) -> str:
        return f"<Dep {self.predecessor_id} → {self.successor_id} [{self.dependency_type}]>"
