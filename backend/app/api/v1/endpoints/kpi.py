from uuid import UUID

from fastapi import APIRouter, Depends, Query
from sqlalchemy.ext.asyncio import AsyncSession

from app.db.session import get_db
from app.models.enums import UserRole
from app.models.user import User
from app.schemas.base import PaginatedResponse, PaginationParams
from app.schemas.kpi import (
    KPIIndicatorCreate, KPIIndicatorUpdate, KPIIndicatorResponse,
    KPITargetCreate, KPITargetUpdate, KPITargetResponse,
    KPIScoreCreate, KPIScoreResponse,
    KPIDashboard,
)
from app.services.auth_service import get_current_active_user, require_roles
from app.services.kpi_service import KPIService

router = APIRouter(prefix="/kpi", tags=["KPI Management"])


# ── Indicators ───────────────────────────────────────────────────────────────

@router.get("/indicators", response_model=list[KPIIndicatorResponse])
async def list_indicators(
    active_only: bool = True,
    db: AsyncSession = Depends(get_db),
    _: User = Depends(get_current_active_user),
):
    from sqlalchemy import select
    from app.models.kpi import KPIIndicator
    query = select(KPIIndicator)
    if active_only:
        query = query.where(KPIIndicator.is_active == True)
    result = await db.execute(query)
    return result.scalars().all()


@router.post("/indicators", response_model=KPIIndicatorResponse, status_code=201)
async def create_indicator(
    data: KPIIndicatorCreate,
    db: AsyncSession = Depends(get_db),
    _: User = Depends(require_roles(UserRole.SUPER_ADMIN, UserRole.ADMIN, UserRole.MANAGER)),
):
    svc = KPIService(db)
    return await svc.create_indicator(data)


@router.get("/indicators/{indicator_id}", response_model=KPIIndicatorResponse)
async def get_indicator(
    indicator_id: UUID,
    db: AsyncSession = Depends(get_db),
    _: User = Depends(get_current_active_user),
):
    svc = KPIService(db)
    return await svc.get_indicator_or_404(indicator_id)


@router.patch("/indicators/{indicator_id}", response_model=KPIIndicatorResponse)
async def update_indicator(
    indicator_id: UUID,
    data: KPIIndicatorUpdate,
    db: AsyncSession = Depends(get_db),
    _: User = Depends(require_roles(UserRole.SUPER_ADMIN, UserRole.ADMIN)),
):
    svc = KPIService(db)
    return await svc.update_indicator(indicator_id, data)


# ── Targets ──────────────────────────────────────────────────────────────────

@router.post("/targets", response_model=KPITargetResponse, status_code=201)
async def create_target(
    data: KPITargetCreate,
    db: AsyncSession = Depends(get_db),
    _: User = Depends(require_roles(UserRole.SUPER_ADMIN, UserRole.ADMIN, UserRole.MANAGER)),
):
    svc = KPIService(db)
    return await svc.create_target(data)


@router.get("/targets", response_model=list[KPITargetResponse])
async def list_targets(
    user_id: UUID | None = None,
    period_year: int | None = None,
    db: AsyncSession = Depends(get_db),
    _: User = Depends(get_current_active_user),
):
    from sqlalchemy import select
    from app.models.kpi import KPITarget
    query = select(KPITarget)
    if user_id:
        query = query.where(KPITarget.user_id == user_id)
    if period_year:
        query = query.where(KPITarget.period_year == period_year)
    result = await db.execute(query)
    return result.scalars().all()


# ── Scores ───────────────────────────────────────────────────────────────────

@router.post("/scores", response_model=KPIScoreResponse, status_code=201)
async def submit_score(
    data: KPIScoreCreate,
    db: AsyncSession = Depends(get_db),
    _: User = Depends(get_current_active_user),
):
    """Input realisasi KPI."""
    svc = KPIService(db)
    return await svc.submit_score(data)


# ── Dashboard ────────────────────────────────────────────────────────────────

@router.get("/dashboard/{user_id}", response_model=KPIDashboard)
async def get_dashboard(
    user_id: UUID,
    period_year: int = Query(...),
    period_number: int = Query(..., ge=1, le=12),
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_active_user),
):
    """KPI dashboard per user per periode."""
    # User hanya bisa lihat dashboard dirinya sendiri (kecuali manager/admin)
    if current_user.id != user_id and current_user.role not in (
        UserRole.SUPER_ADMIN, UserRole.ADMIN, UserRole.MANAGER
    ):
        from app.core.exceptions import forbidden
        raise forbidden()

    svc = KPIService(db)
    return await svc.get_user_dashboard(user_id, period_year, period_number)


@router.get("/dashboard/me/summary", response_model=KPIDashboard)
async def my_kpi_dashboard(
    period_year: int = Query(...),
    period_number: int = Query(..., ge=1, le=12),
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_active_user),
):
    svc = KPIService(db)
    return await svc.get_user_dashboard(current_user.id, period_year, period_number)
