"""RKAP endpoints — GET/POST /api/v1/rkap, nested items CRUD."""
from uuid import UUID

from fastapi import APIRouter, Depends, Query
from sqlalchemy import select, func
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.exceptions import not_found, conflict
from app.db.repository import BaseRepository
from app.db.session import get_db
from app.models.enums import UserRole
from app.models.rkap import RKAP, RKAPItem
from app.models.user import User
from app.schemas.base import PaginatedResponse, PaginationParams
from app.schemas.rkap import (
    RKAPCreate, RKAPUpdate, RKAPResponse,
    RKAPItemCreate, RKAPItemUpdate, RKAPItemResponse,
)
from app.services.auth_service import get_current_active_user, require_roles

router = APIRouter(prefix="/rkap", tags=["RKAP"])

_WRITE_ROLES = (UserRole.SUPER_ADMIN, UserRole.ADMIN, UserRole.MANAGER)
_ADMIN_ROLES = (UserRole.SUPER_ADMIN, UserRole.ADMIN)


# ── RKAP CRUD ────────────────────────────────────────────────────────────────

@router.get("", response_model=PaginatedResponse[RKAPResponse])
async def list_rkap(
    pagination: PaginationParams = Depends(),
    year: int | None = Query(default=None),
    status: str | None = Query(default=None),
    db: AsyncSession = Depends(get_db),
    _: User = Depends(get_current_active_user),
):
    """List semua RKAP dengan pagination."""
    filters = []
    if year:
        filters.append(RKAP.year == year)
    if status:
        filters.append(RKAP.status == status)

    repo = BaseRepository(RKAP, db)
    items, total = await repo.get_multi(
        skip=pagination.skip,
        limit=pagination.limit,
        filters=filters,
        order_by=RKAP.year.desc(),
    )

    # Hitung item_count untuk setiap RKAP
    result = []
    for rkap in items:
        count_res = await db.execute(
            select(func.count()).select_from(RKAPItem).where(RKAPItem.rkap_id == rkap.id)
        )
        item_count = count_res.scalar_one()
        r = RKAPResponse.model_validate(rkap)
        r.item_count = item_count
        result.append(r)

    return PaginatedResponse.build(result, total, pagination.page, pagination.size)


@router.post("", response_model=RKAPResponse, status_code=201)
async def create_rkap(
    data: RKAPCreate,
    db: AsyncSession = Depends(get_db),
    _: User = Depends(require_roles(*_WRITE_ROLES)),
):
    """Buat RKAP baru. Satu RKAP per tahun."""
    existing = await db.execute(select(RKAP).where(RKAP.year == data.year))
    if existing.scalar_one_or_none():
        raise conflict(f"RKAP tahun {data.year} sudah ada")

    repo = BaseRepository(RKAP, db)
    return await repo.create(data.model_dump())


@router.get("/{rkap_id}", response_model=RKAPResponse)
async def get_rkap(
    rkap_id: UUID,
    db: AsyncSession = Depends(get_db),
    _: User = Depends(get_current_active_user),
):
    repo = BaseRepository(RKAP, db)
    rkap = await repo.get(rkap_id)
    if not rkap:
        raise not_found("RKAP", rkap_id)

    count_res = await db.execute(
        select(func.count()).select_from(RKAPItem).where(RKAPItem.rkap_id == rkap.id)
    )
    r = RKAPResponse.model_validate(rkap)
    r.item_count = count_res.scalar_one()
    return r


@router.patch("/{rkap_id}", response_model=RKAPResponse)
async def update_rkap(
    rkap_id: UUID,
    data: RKAPUpdate,
    db: AsyncSession = Depends(get_db),
    _: User = Depends(require_roles(*_WRITE_ROLES)),
):
    repo = BaseRepository(RKAP, db)
    rkap = await repo.get(rkap_id)
    if not rkap:
        raise not_found("RKAP", rkap_id)
    return await repo.update(rkap, data.model_dump(exclude_unset=True))


@router.delete("/{rkap_id}", status_code=204)
async def delete_rkap(
    rkap_id: UUID,
    db: AsyncSession = Depends(get_db),
    _: User = Depends(require_roles(*_ADMIN_ROLES)),
):
    repo = BaseRepository(RKAP, db)
    rkap = await repo.get(rkap_id)
    if not rkap:
        raise not_found("RKAP", rkap_id)
    await repo.delete(rkap)


# ── RKAP Items ───────────────────────────────────────────────────────────────

@router.get("/{rkap_id}/items", response_model=list[RKAPItemResponse])
async def list_items(
    rkap_id: UUID,
    division_id: UUID | None = Query(default=None),
    db: AsyncSession = Depends(get_db),
    _: User = Depends(get_current_active_user),
):
    """List semua line item dalam sebuah RKAP."""
    # Verifikasi RKAP ada
    rkap_repo = BaseRepository(RKAP, db)
    if not await rkap_repo.exists(rkap_id):
        raise not_found("RKAP", rkap_id)

    query = select(RKAPItem).where(RKAPItem.rkap_id == rkap_id)
    if division_id:
        query = query.where(RKAPItem.division_id == division_id)
    query = query.order_by(RKAPItem.created_at)

    result = await db.execute(query)
    items = result.scalars().all()

    # Sertakan absorption_pct dari property model
    return [
        RKAPItemResponse(
            id=item.id,
            rkap_id=item.rkap_id,
            division_id=item.division_id,
            activity_name=item.activity_name,
            budget_planned=item.budget_planned,
            budget_realized=item.budget_realized,
            q1_target=item.q1_target,
            q2_target=item.q2_target,
            q3_target=item.q3_target,
            q4_target=item.q4_target,
            notes=item.notes,
            absorption_pct=item.absorption_pct,
            created_at=item.created_at,
            updated_at=item.updated_at,
        )
        for item in items
    ]


@router.post("/{rkap_id}/items", response_model=RKAPItemResponse, status_code=201)
async def create_item(
    rkap_id: UUID,
    data: RKAPItemCreate,
    db: AsyncSession = Depends(get_db),
    _: User = Depends(require_roles(*_WRITE_ROLES)),
):
    """Tambah line item ke RKAP."""
    rkap_repo = BaseRepository(RKAP, db)
    if not await rkap_repo.exists(rkap_id):
        raise not_found("RKAP", rkap_id)

    item_repo = BaseRepository(RKAPItem, db)
    payload = data.model_dump()
    payload["rkap_id"] = rkap_id
    item = await item_repo.create(payload)
    return RKAPItemResponse(
        id=item.id,
        rkap_id=item.rkap_id,
        division_id=item.division_id,
        activity_name=item.activity_name,
        budget_planned=item.budget_planned,
        budget_realized=item.budget_realized,
        q1_target=item.q1_target,
        q2_target=item.q2_target,
        q3_target=item.q3_target,
        q4_target=item.q4_target,
        notes=item.notes,
        absorption_pct=item.absorption_pct,
        created_at=item.created_at,
        updated_at=item.updated_at,
    )


@router.patch("/{rkap_id}/items/{item_id}", response_model=RKAPItemResponse)
async def update_item(
    rkap_id: UUID,
    item_id: UUID,
    data: RKAPItemUpdate,
    db: AsyncSession = Depends(get_db),
    _: User = Depends(require_roles(*_WRITE_ROLES)),
):
    item_repo = BaseRepository(RKAPItem, db)
    item = await item_repo.get(item_id)
    if not item or item.rkap_id != rkap_id:
        raise not_found("RKAPItem", item_id)
    item = await item_repo.update(item, data.model_dump(exclude_unset=True))
    return RKAPItemResponse(
        id=item.id,
        rkap_id=item.rkap_id,
        division_id=item.division_id,
        activity_name=item.activity_name,
        budget_planned=item.budget_planned,
        budget_realized=item.budget_realized,
        q1_target=item.q1_target,
        q2_target=item.q2_target,
        q3_target=item.q3_target,
        q4_target=item.q4_target,
        notes=item.notes,
        absorption_pct=item.absorption_pct,
        created_at=item.created_at,
        updated_at=item.updated_at,
    )


@router.delete("/{rkap_id}/items/{item_id}", status_code=204)
async def delete_item(
    rkap_id: UUID,
    item_id: UUID,
    db: AsyncSession = Depends(get_db),
    _: User = Depends(require_roles(*_ADMIN_ROLES)),
):
    item_repo = BaseRepository(RKAPItem, db)
    item = await item_repo.get(item_id)
    if not item or item.rkap_id != rkap_id:
        raise not_found("RKAPItem", item_id)
    await item_repo.delete(item)
