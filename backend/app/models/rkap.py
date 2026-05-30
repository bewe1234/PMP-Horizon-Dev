"""
Models: RKAP, RKAPItem, ProductLifecycle, LifecycleGate
"""
import uuid
from datetime import date
from decimal import Decimal
from typing import TYPE_CHECKING

from sqlalchemy import Date, ForeignKey, Integer, Numeric, String, Text
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db.session import Base
from app.models.mixins import AuditMixin
from app.models.enums import ApprovalStatus, ProductLifecycleStage

if TYPE_CHECKING:
    from app.models.user import Division, User


class RKAP(Base, AuditMixin):
    """Rencana Kerja dan Anggaran Perusahaan per tahun."""
    __tablename__ = "rkap"

    year: Mapped[int] = mapped_column(Integer, nullable=False, unique=True)
    title: Mapped[str] = mapped_column(String(200), nullable=False)
    description: Mapped[str | None] = mapped_column(Text, nullable=True)
    status: Mapped[ApprovalStatus] = mapped_column(nullable=False, default=ApprovalStatus.PENDING)
    total_budget: Mapped[Decimal] = mapped_column(Numeric(20, 2), nullable=False, default=Decimal("0"))
    approved_at: Mapped[date | None] = mapped_column(Date, nullable=True)
    approved_by_id: Mapped[uuid.UUID | None] = mapped_column(
        UUID(as_uuid=True), ForeignKey("users.id"), nullable=True
    )

    # Relationships
    approved_by: Mapped["User | None"] = relationship("User")
    items: Mapped[list["RKAPItem"]] = relationship("RKAPItem", back_populates="rkap")

    def __repr__(self) -> str:
        return f"<RKAP {self.year}: {self.title}>"


class RKAPItem(Base, AuditMixin):
    """Line item dalam RKAP, per divisi."""
    __tablename__ = "rkap_items"

    rkap_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), ForeignKey("rkap.id"), nullable=False, index=True
    )
    division_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), ForeignKey("divisions.id"), nullable=False
    )
    activity_name: Mapped[str] = mapped_column(String(300), nullable=False)
    budget_planned: Mapped[Decimal] = mapped_column(Numeric(20, 2), nullable=False)
    budget_realized: Mapped[Decimal] = mapped_column(Numeric(20, 2), nullable=False, default=Decimal("0"))
    q1_target: Mapped[Decimal | None] = mapped_column(Numeric(20, 2), nullable=True)
    q2_target: Mapped[Decimal | None] = mapped_column(Numeric(20, 2), nullable=True)
    q3_target: Mapped[Decimal | None] = mapped_column(Numeric(20, 2), nullable=True)
    q4_target: Mapped[Decimal | None] = mapped_column(Numeric(20, 2), nullable=True)
    notes: Mapped[str | None] = mapped_column(Text, nullable=True)

    # Relationships
    rkap: Mapped["RKAP"] = relationship("RKAP", back_populates="items")
    division: Mapped["Division"] = relationship("Division")

    @property
    def absorption_pct(self) -> Decimal:
        if self.budget_planned == 0:
            return Decimal("0")
        return (self.budget_realized / self.budget_planned * 100).quantize(Decimal("0.01"))

    def __repr__(self) -> str:
        return f"<RKAPItem {self.activity_name[:40]}>"


class ProductLifecycle(Base, AuditMixin):
    """Lifecycle produk Pindad dengan gate management."""
    __tablename__ = "product_lifecycles"

    product_code: Mapped[str] = mapped_column(String(50), nullable=False, unique=True, index=True)
    product_name: Mapped[str] = mapped_column(String(200), nullable=False)
    current_stage: Mapped[ProductLifecycleStage] = mapped_column(nullable=False, default=ProductLifecycleStage.CONCEPT)
    description: Mapped[str | None] = mapped_column(Text, nullable=True)
    pic_id: Mapped[uuid.UUID | None] = mapped_column(UUID(as_uuid=True), ForeignKey("users.id"), nullable=True)

    # Relationships
    pic: Mapped["User | None"] = relationship("User")
    gates: Mapped[list["LifecycleGate"]] = relationship(
        "LifecycleGate", back_populates="lifecycle", order_by="LifecycleGate.gate_order"
    )

    def __repr__(self) -> str:
        return f"<ProductLifecycle {self.product_code}: {self.current_stage}>"


class LifecycleGate(Base, AuditMixin):
    """
    Gate checkpoint dalam lifecycle produk.
    Produk harus melewati gate review sebelum lanjut ke stage berikutnya.
    """
    __tablename__ = "lifecycle_gates"

    lifecycle_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), ForeignKey("product_lifecycles.id"), nullable=False, index=True
    )
    gate_order: Mapped[int] = mapped_column(Integer, nullable=False)
    stage: Mapped[ProductLifecycleStage] = mapped_column(nullable=False)
    gate_name: Mapped[str] = mapped_column(String(150), nullable=False)
    criteria: Mapped[str | None] = mapped_column(Text, nullable=True)
    status: Mapped[ApprovalStatus] = mapped_column(nullable=False, default=ApprovalStatus.PENDING)
    planned_date: Mapped[date | None] = mapped_column(Date, nullable=True)
    actual_date: Mapped[date | None] = mapped_column(Date, nullable=True)
    reviewer_id: Mapped[uuid.UUID | None] = mapped_column(
        UUID(as_uuid=True), ForeignKey("users.id"), nullable=True
    )
    review_notes: Mapped[str | None] = mapped_column(Text, nullable=True)

    # Relationships
    lifecycle: Mapped["ProductLifecycle"] = relationship("ProductLifecycle", back_populates="gates")
    reviewer: Mapped["User | None"] = relationship("User")

    def __repr__(self) -> str:
        return f"<LifecycleGate {self.gate_name} [{self.status}]>"
