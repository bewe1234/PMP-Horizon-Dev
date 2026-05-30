from uuid import UUID

from fastapi import APIRouter, Depends, Query
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.exceptions import not_found, conflict
from app.core.security import hash_password
from app.db.repository import BaseRepository
from app.db.session import get_db
from app.models.enums import UserRole
from app.models.user import User, Division, Position
from app.schemas.base import PaginatedResponse, PaginationParams
from app.schemas.user import (
    UserCreate, UserUpdate, UserResponse,
    DivisionCreate, DivisionUpdate, DivisionResponse,
    PositionCreate, PositionUpdate, PositionResponse,
)
from app.services.auth_service import get_current_active_user, require_roles

router = APIRouter(prefix="/users", tags=["Users"])


# ── Users ────────────────────────────────────────────────────────────────────

@router.get("", response_model=PaginatedResponse[UserResponse])
async def list_users(
    pagination: PaginationParams = Depends(),
    division_id: UUID | None = None,
    role: UserRole | None = None,
    db: AsyncSession = Depends(get_db),
    _: User = Depends(get_current_active_user),
):
    repo = BaseRepository(User, db)
    filters = [User.is_deleted == False]
    if division_id:
        filters.append(User.division_id == division_id)
    if role:
        filters.append(User.role == role)

    items, total = await repo.get_multi(
        skip=pagination.skip, limit=pagination.limit, filters=filters
    )
    return PaginatedResponse.build(items, total, pagination.page, pagination.size)


@router.post("", response_model=UserResponse, status_code=201)
async def create_user(
    data: UserCreate,
    db: AsyncSession = Depends(get_db),
    _: User = Depends(require_roles(UserRole.SUPER_ADMIN, UserRole.ADMIN)),
):
    from sqlalchemy import select
    existing = await db.execute(select(User).where(User.email == data.email))
    if existing.scalar_one_or_none():
        raise conflict(f"Email '{data.email}' sudah terdaftar")

    repo = BaseRepository(User, db)
    payload = data.model_dump(exclude={"password"})
    payload["hashed_password"] = hash_password(data.password)
    return await repo.create(payload)


@router.get("/{user_id}", response_model=UserResponse)
async def get_user(
    user_id: UUID,
    db: AsyncSession = Depends(get_db),
    _: User = Depends(get_current_active_user),
):
    repo = BaseRepository(User, db)
    user = await repo.get(user_id)
    if not user or user.is_deleted:
        raise not_found("User", user_id)
    return user


@router.patch("/{user_id}", response_model=UserResponse)
async def update_user(
    user_id: UUID,
    data: UserUpdate,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_active_user),
):
    # Hanya admin atau user sendiri yang bisa update
    if current_user.id != user_id and current_user.role not in (UserRole.SUPER_ADMIN, UserRole.ADMIN):
        from app.core.exceptions import forbidden
        raise forbidden()

    repo = BaseRepository(User, db)
    user = await repo.get(user_id)
    if not user or user.is_deleted:
        raise not_found("User", user_id)
    return await repo.update(user, data.model_dump(exclude_unset=True))


# ── Divisions ────────────────────────────────────────────────────────────────

div_router = APIRouter(prefix="/divisions", tags=["Organization"])


@div_router.get("", response_model=list[DivisionResponse])
async def list_divisions(
    db: AsyncSession = Depends(get_db),
    _: User = Depends(get_current_active_user),
):
    repo = BaseRepository(Division, db)
    items, _ = await repo.get_multi(limit=200)
    return items


@div_router.post("", response_model=DivisionResponse, status_code=201)
async def create_division(
    data: DivisionCreate,
    db: AsyncSession = Depends(get_db),
    _: User = Depends(require_roles(UserRole.SUPER_ADMIN, UserRole.ADMIN)),
):
    repo = BaseRepository(Division, db)
    return await repo.create(data.model_dump())


@div_router.delete("/{division_id}", status_code=204)
async def delete_division(
    division_id: UUID,
    db: AsyncSession = Depends(get_db),
    _: User = Depends(require_roles(UserRole.SUPER_ADMIN, UserRole.ADMIN)),
):
    repo = BaseRepository(Division, db)
    div = await repo.get(division_id)
    if not div:
        raise not_found("Division", division_id)
    await repo.delete(div)


@div_router.patch("/{division_id}", response_model=DivisionResponse)
async def update_division(
    division_id: UUID,
    data: DivisionUpdate,
    db: AsyncSession = Depends(get_db),
    _: User = Depends(require_roles(UserRole.SUPER_ADMIN, UserRole.ADMIN)),
):
    repo = BaseRepository(Division, db)
    div = await repo.get(division_id)
    if not div:
        raise not_found("Division", division_id)
    return await repo.update(div, data.model_dump(exclude_unset=True))


# ── Positions ────────────────────────────────────────────────────────────────

pos_router = APIRouter(prefix="/positions", tags=["Organization"])


@pos_router.get("", response_model=list[PositionResponse])
async def list_positions(
    division_id: UUID | None = None,
    db: AsyncSession = Depends(get_db),
    _: User = Depends(get_current_active_user),
):
    from sqlalchemy import select
    query = select(Position)
    if division_id:
        query = query.where(Position.division_id == division_id)
    result = await db.execute(query)
    return result.scalars().all()


@pos_router.post("", response_model=PositionResponse, status_code=201)
async def create_position(
    data: PositionCreate,
    db: AsyncSession = Depends(get_db),
    _: User = Depends(require_roles(UserRole.SUPER_ADMIN, UserRole.ADMIN)),
):
    repo = BaseRepository(Position, db)
    return await repo.create(data.model_dump())


@pos_router.patch("/{position_id}", response_model=PositionResponse)
async def update_position(
    position_id: UUID,
    data: PositionUpdate,
    db: AsyncSession = Depends(get_db),
    _: User = Depends(require_roles(UserRole.SUPER_ADMIN, UserRole.ADMIN)),
):
    repo = BaseRepository(Position, db)
    pos = await repo.get(position_id)
    if not pos:
        raise not_found("Position", position_id)
    return await repo.update(pos, data.model_dump(exclude_unset=True))


@pos_router.delete("/{position_id}", status_code=204)
async def delete_position(
    position_id: UUID,
    db: AsyncSession = Depends(get_db),
    _: User = Depends(require_roles(UserRole.SUPER_ADMIN, UserRole.ADMIN)),
):
    repo = BaseRepository(Position, db)
    pos = await repo.get(position_id)
    if not pos:
        raise not_found("Position", position_id)
    await repo.delete(pos)
