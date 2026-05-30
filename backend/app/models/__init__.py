"""
Import semua model agar Alembic autogenerate bisa mendeteksi semua tabel.
"""
from app.models.user import User, Division, Position  # noqa: F401
from app.models.kpi import KPIIndicator, KPITarget, KPIScore  # noqa: F401
from app.models.work_card import WorkCard, WorkCardComment  # noqa: F401
from app.models.approval import ApprovalFlow, ApprovalStep  # noqa: F401
from app.models.dependency import WorkCardDependency  # noqa: F401
from app.models.rkap import RKAP, RKAPItem, ProductLifecycle, LifecycleGate  # noqa: F401
from app.models.arbitration import Arbitration, ArbitrationWorkCard  # noqa: F401

__all__ = [
    "User", "Division", "Position",
    "KPIIndicator", "KPITarget", "KPIScore",
    "WorkCard", "WorkCardComment",
    "ApprovalFlow", "ApprovalStep",
    "WorkCardDependency",
    "RKAP", "RKAPItem", "ProductLifecycle", "LifecycleGate",
    "Arbitration", "ArbitrationWorkCard",
]
