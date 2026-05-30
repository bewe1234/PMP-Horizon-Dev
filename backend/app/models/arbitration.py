"""
Model: Arbitration
Penyelesaian konflik antar work card / keputusan yang berbenturan.
"""
import uuid
from datetime import datetime
from typing import TYPE_CHECKING

from sqlalchemy import DateTime, ForeignKey, String, Text
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db.session import Base
from app.models.mixins import AuditMixin
from app.models.enums import ArbitrationStatus

if TYPE_CHECKING:
    from app.models.user import User
    from app.models.work_card import WorkCard


class Arbitration(Base, AuditMixin):
    """Konflik yang diajukan untuk penyelesaian."""
    __tablename__ = "arbitrations"

    title: Mapped[str] = mapped_column(String(300), nullable=False)
    description: Mapped[str] = mapped_column(Text, nullable=False)
    status: Mapped[ArbitrationStatus] = mapped_column(nullable=False, default=ArbitrationStatus.OPEN)

    # WorkCard yang terlibat (bisa lebih dari satu, simpan sebagai secondary table)
    raised_by_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), ForeignKey("users.id"), nullable=False
    )
    arbiter_id: Mapped[uuid.UUID | None] = mapped_column(
        UUID(as_uuid=True), ForeignKey("users.id"), nullable=True
    )

    resolution: Mapped[str | None] = mapped_column(Text, nullable=True)
    resolved_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)

    # Relationships
    raised_by: Mapped["User"] = relationship("User", foreign_keys=[raised_by_id])
    arbiter: Mapped["User | None"] = relationship("User", foreign_keys=[arbiter_id])
    involved_cards: Mapped[list["ArbitrationWorkCard"]] = relationship(
        "ArbitrationWorkCard", back_populates="arbitration"
    )

    def __repr__(self) -> str:
        return f"<Arbitration {self.id}: {self.title[:40]} [{self.status}]>"


class ArbitrationWorkCard(Base, AuditMixin):
    """Many-to-many: Arbitration ↔ WorkCard."""
    __tablename__ = "arbitration_work_cards"

    arbitration_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), ForeignKey("arbitrations.id"), nullable=False
    )
    work_card_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), ForeignKey("work_cards.id"), nullable=False
    )
    role_in_conflict: Mapped[str | None] = mapped_column(String(100), nullable=True)

    # Relationships
    arbitration: Mapped["Arbitration"] = relationship("Arbitration", back_populates="involved_cards")
    work_card: Mapped["WorkCard"] = relationship("WorkCard")
