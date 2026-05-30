"""
Models: User, Division, Position
"""
import uuid
from typing import TYPE_CHECKING

from sqlalchemy import ForeignKey, String, Text
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db.session import Base
from app.models.mixins import AuditMixin, SoftDeleteMixin
from app.models.enums import UserRole

if TYPE_CHECKING:
    from app.models.work_card import WorkCard
    from app.models.kpi import KPIScore


class Division(Base, AuditMixin):
    __tablename__ = "divisions"

    name: Mapped[str] = mapped_column(String(100), nullable=False, unique=True)
    code: Mapped[str] = mapped_column(String(20), nullable=False, unique=True)
    description: Mapped[str | None] = mapped_column(Text, nullable=True)
    parent_id: Mapped[uuid.UUID | None] = mapped_column(
        UUID(as_uuid=True), ForeignKey("divisions.id"), nullable=True
    )

    # Relationships
    parent: Mapped["Division | None"] = relationship("Division", remote_side="Division.id", back_populates="children")
    children: Mapped[list["Division"]] = relationship("Division", back_populates="parent")
    positions: Mapped[list["Position"]] = relationship("Position", back_populates="division")
    users: Mapped[list["User"]] = relationship("User", back_populates="division")

    def __repr__(self) -> str:
        return f"<Division {self.code}: {self.name}>"


class Position(Base, AuditMixin):
    __tablename__ = "positions"

    title: Mapped[str] = mapped_column(String(150), nullable=False)
    code: Mapped[str] = mapped_column(String(30), nullable=False, unique=True)
    level: Mapped[int] = mapped_column(nullable=False, default=1)  # 1=staff, 2=supervisor, 3=manager, dst
    division_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), ForeignKey("divisions.id"), nullable=False
    )

    # Relationships
    division: Mapped["Division"] = relationship("Division", back_populates="positions")
    users: Mapped[list["User"]] = relationship("User", back_populates="position")

    def __repr__(self) -> str:
        return f"<Position {self.code}: {self.title}>"


class User(Base, AuditMixin, SoftDeleteMixin):
    __tablename__ = "users"

    employee_id: Mapped[str] = mapped_column(String(20), nullable=False, unique=True, index=True)
    full_name: Mapped[str] = mapped_column(String(200), nullable=False)
    email: Mapped[str] = mapped_column(String(255), nullable=False, unique=True, index=True)
    hashed_password: Mapped[str] = mapped_column(String(255), nullable=False)
    role: Mapped[UserRole] = mapped_column(nullable=False, default=UserRole.EMPLOYEE)
    is_active: Mapped[bool] = mapped_column(nullable=False, default=True)
    phone: Mapped[str | None] = mapped_column(String(20), nullable=True)
    avatar_url: Mapped[str | None] = mapped_column(String(500), nullable=True)

    division_id: Mapped[uuid.UUID | None] = mapped_column(
        UUID(as_uuid=True), ForeignKey("divisions.id"), nullable=True
    )
    position_id: Mapped[uuid.UUID | None] = mapped_column(
        UUID(as_uuid=True), ForeignKey("positions.id"), nullable=True
    )
    manager_id: Mapped[uuid.UUID | None] = mapped_column(
        UUID(as_uuid=True), ForeignKey("users.id"), nullable=True
    )

    # Relationships
    division: Mapped["Division | None"] = relationship("Division", back_populates="users")
    position: Mapped["Position | None"] = relationship("Position", back_populates="users")
    manager: Mapped["User | None"] = relationship("User", remote_side="User.id", back_populates="subordinates")
    subordinates: Mapped[list["User"]] = relationship("User", back_populates="manager")

    assigned_work_cards: Mapped[list["WorkCard"]] = relationship(
        "WorkCard", foreign_keys="WorkCard.assignee_id", back_populates="assignee"
    )
    created_work_cards: Mapped[list["WorkCard"]] = relationship(
        "WorkCard", foreign_keys="WorkCard.created_by_id", back_populates="created_by"
    )
    kpi_scores: Mapped[list["KPIScore"]] = relationship("KPIScore", back_populates="user")

    def __repr__(self) -> str:
        return f"<User {self.employee_id}: {self.full_name}>"
