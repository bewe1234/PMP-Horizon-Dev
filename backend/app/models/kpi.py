"""
Models: KPIIndicator, KPITarget, KPIScore
Mengikuti framework Balanced Scorecard (BSC) — 4 perspektif.
"""
import uuid
from datetime import date
from decimal import Decimal
from typing import TYPE_CHECKING

from sqlalchemy import Date, ForeignKey, Numeric, String, Text, Integer
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db.session import Base
from app.models.mixins import AuditMixin
from app.models.enums import KPIType, KPICategory, KPIPeriod, KPIScoreStatus

if TYPE_CHECKING:
    from app.models.user import User, Division
    from app.models.work_card import WorkCard


class KPIIndicator(Base, AuditMixin):
    """
    Master indikator KPI.
    Contoh: 'Persentase OTD (On-Time Delivery)', 'Tingkat Kepuasan Pelanggan'
    """
    __tablename__ = "kpi_indicators"

    code: Mapped[str] = mapped_column(String(30), nullable=False, unique=True, index=True)
    name: Mapped[str] = mapped_column(String(200), nullable=False)
    description: Mapped[str | None] = mapped_column(Text, nullable=True)
    category: Mapped[KPICategory] = mapped_column(nullable=False)
    kpi_type: Mapped[KPIType] = mapped_column(nullable=False, default=KPIType.QUANTITATIVE)
    unit: Mapped[str | None] = mapped_column(String(50), nullable=True)  # %, Rp, unit, hari
    weight: Mapped[Decimal] = mapped_column(Numeric(5, 2), nullable=False, default=Decimal("1.0"))
    is_active: Mapped[bool] = mapped_column(nullable=False, default=True)

    # Siapa pemilik KPI ini (division / personal)
    owner_division_id: Mapped[uuid.UUID | None] = mapped_column(
        UUID(as_uuid=True), ForeignKey("divisions.id"), nullable=True
    )

    # Relationships
    owner_division: Mapped["Division | None"] = relationship("Division")
    targets: Mapped[list["KPITarget"]] = relationship("KPITarget", back_populates="indicator")
    scores: Mapped[list["KPIScore"]] = relationship("KPIScore", back_populates="indicator")

    def __repr__(self) -> str:
        return f"<KPIIndicator {self.code}: {self.name}>"


class KPITarget(Base, AuditMixin):
    """
    Target KPI per periode per user/divisi.
    """
    __tablename__ = "kpi_targets"

    indicator_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), ForeignKey("kpi_indicators.id"), nullable=False
    )
    user_id: Mapped[uuid.UUID | None] = mapped_column(
        UUID(as_uuid=True), ForeignKey("users.id"), nullable=True
    )
    division_id: Mapped[uuid.UUID | None] = mapped_column(
        UUID(as_uuid=True), ForeignKey("divisions.id"), nullable=True
    )
    period: Mapped[KPIPeriod] = mapped_column(nullable=False)
    period_year: Mapped[int] = mapped_column(Integer, nullable=False)
    period_number: Mapped[int] = mapped_column(Integer, nullable=False)  # bulan ke-N / kuartal ke-N

    target_value: Mapped[Decimal] = mapped_column(Numeric(15, 4), nullable=False)
    minimum_value: Mapped[Decimal | None] = mapped_column(Numeric(15, 4), nullable=True)
    stretch_value: Mapped[Decimal | None] = mapped_column(Numeric(15, 4), nullable=True)

    # Relationships
    indicator: Mapped["KPIIndicator"] = relationship("KPIIndicator", back_populates="targets")
    user: Mapped["User | None"] = relationship("User")
    division: Mapped["Division | None"] = relationship("Division")
    scores: Mapped[list["KPIScore"]] = relationship("KPIScore", back_populates="target")

    def __repr__(self) -> str:
        return f"<KPITarget {self.indicator_id} period={self.period_year}/{self.period_number}>"


class KPIScore(Base, AuditMixin):
    """
    Realisasi / aktual pencapaian KPI.
    """
    __tablename__ = "kpi_scores"

    indicator_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), ForeignKey("kpi_indicators.id"), nullable=False, index=True
    )
    target_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), ForeignKey("kpi_targets.id"), nullable=False
    )
    user_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), ForeignKey("users.id"), nullable=False, index=True
    )

    actual_value: Mapped[Decimal] = mapped_column(Numeric(15, 4), nullable=False)
    achievement_pct: Mapped[Decimal] = mapped_column(Numeric(6, 2), nullable=False)  # actual/target * 100
    weighted_score: Mapped[Decimal] = mapped_column(Numeric(6, 2), nullable=False)
    status: Mapped[KPIScoreStatus] = mapped_column(nullable=False)

    evidence_url: Mapped[str | None] = mapped_column(String(500), nullable=True)
    notes: Mapped[str | None] = mapped_column(Text, nullable=True)
    scored_date: Mapped[date] = mapped_column(Date, nullable=False)

    # Relationships
    indicator: Mapped["KPIIndicator"] = relationship("KPIIndicator", back_populates="scores")
    target: Mapped["KPITarget"] = relationship("KPITarget", back_populates="scores")
    user: Mapped["User"] = relationship("User", back_populates="kpi_scores")
    work_cards: Mapped[list["WorkCard"]] = relationship("WorkCard", back_populates="kpi_score")

    @classmethod
    def compute_status(cls, achievement_pct: Decimal) -> KPIScoreStatus:
        if achievement_pct >= 110:
            return KPIScoreStatus.EXCEED
        elif achievement_pct >= 90:
            return KPIScoreStatus.ACHIEVE
        elif achievement_pct >= 70:
            return KPIScoreStatus.BELOW
        return KPIScoreStatus.CRITICAL

    def __repr__(self) -> str:
        return f"<KPIScore user={self.user_id} achievement={self.achievement_pct}%>"
