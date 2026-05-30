from uuid import UUID

from fastapi import APIRouter, Depends, Query
from sqlalchemy.ext.asyncio import AsyncSession

from app.db.session import get_db
from app.models.enums import WorkCardStatus, WorkCardPriority, ProjectType
from app.models.user import User
from app.schemas.base import PaginatedResponse, PaginationParams
from app.schemas.work_card import (
    WorkCardCreate, WorkCardUpdate, WorkCardResponse, WorkCardDetail,
    WorkCardStatusUpdate, WorkCardProgressUpdate,
    CommentCreate, CommentResponse,
)
from app.models.enums import UserRole
from app.services.auth_service import get_current_active_user
from app.services.work_card_service import WorkCardService

_PRIVILEGED = (UserRole.SUPER_ADMIN, UserRole.ADMIN, UserRole.MANAGER)

router = APIRouter(prefix="/work-cards", tags=["Work Cards"])


@router.get("", response_model=PaginatedResponse[WorkCardResponse])
async def list_work_cards(
    pagination: PaginationParams = Depends(),
    assignee_id: UUID | None = None,
    status: WorkCardStatus | None = None,
    priority: WorkCardPriority | None = None,
    project_type: ProjectType | None = None,
    db: AsyncSession = Depends(get_db),
    _: User = Depends(get_current_active_user),
):
    from sqlalchemy import select
    from app.models.work_card import WorkCard

    filters = [WorkCard.is_deleted == False]
    if assignee_id:
        filters.append(WorkCard.assignee_id == assignee_id)
    if status:
        filters.append(WorkCard.status == status)
    if priority:
        filters.append(WorkCard.priority == priority)
    if project_type:
        filters.append(WorkCard.project_type == project_type)

    from app.db.repository import BaseRepository
    repo = BaseRepository(WorkCard, db)
    items, total = await repo.get_multi(
        skip=pagination.skip,
        limit=pagination.limit,
        filters=filters,
        order_by=WorkCard.planned_end.asc(),
    )
    return PaginatedResponse.build(items, total, pagination.page, pagination.size)


@router.post("", response_model=WorkCardResponse, status_code=201)
async def create_work_card(
    data: WorkCardCreate,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_active_user),
):
    svc = WorkCardService(db)
    return await svc.create(data, created_by_id=current_user.id)


@router.get("/my-tasks", response_model=list[WorkCardResponse])
async def my_tasks(
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_active_user),
):
    """Shortcut: semua work card yang di-assign ke user yang login."""
    svc = WorkCardService(db)
    return await svc.repo.get_by_assignee(current_user.id)


@router.get("/{work_card_id}", response_model=WorkCardDetail)
async def get_work_card(
    work_card_id: UUID,
    db: AsyncSession = Depends(get_db),
    _: User = Depends(get_current_active_user),
):
    svc = WorkCardService(db)
    return await svc.get_or_404(work_card_id)


@router.patch("/{work_card_id}", response_model=WorkCardResponse)
async def update_work_card(
    work_card_id: UUID,
    data: WorkCardUpdate,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_active_user),
):
    svc = WorkCardService(db)
    return await svc.update(work_card_id, data, current_user)


@router.post("/{work_card_id}/status", response_model=WorkCardResponse)
async def change_status(
    work_card_id: UUID,
    data: WorkCardStatusUpdate,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_active_user),
):
    """Ubah status work card dengan validasi state machine."""
    svc = WorkCardService(db)
    return await svc.change_status(work_card_id, data, current_user)


@router.post("/{work_card_id}/progress", response_model=WorkCardResponse)
async def update_progress(
    work_card_id: UUID,
    data: WorkCardProgressUpdate,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_active_user),
):
    from app.core.exceptions import not_found, forbidden
    svc = WorkCardService(db)
    wc = await svc.repo.get(work_card_id)
    if not wc:
        raise not_found("WorkCard", work_card_id)

    is_assignee = wc.assignee_id == current_user.id
    if not is_assignee and current_user.role not in _PRIVILEGED:
        raise forbidden("Hanya assignee atau manager yang dapat mengupdate progress")

    return await svc.repo.update(wc, {"progress_pct": data.progress_pct})


@router.delete("/{work_card_id}", status_code=204)
async def delete_work_card(
    work_card_id: UUID,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_active_user),
):
    svc = WorkCardService(db)
    await svc.soft_delete(work_card_id, current_user)


# ── Comments ─────────────────────────────────────────────────────────────────

@router.post("/{work_card_id}/comments", response_model=CommentResponse, status_code=201)
async def add_comment(
    work_card_id: UUID,
    data: CommentCreate,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_active_user),
):
    svc = WorkCardService(db)
    return await svc.add_comment(
        work_card_id, data.content, current_user.id, data.parent_comment_id
    )


@router.get("/{work_card_id}/comments", response_model=list[CommentResponse])
async def list_comments(
    work_card_id: UUID,
    db: AsyncSession = Depends(get_db),
    _: User = Depends(get_current_active_user),
):
    from sqlalchemy import select
    from app.models.work_card import WorkCardComment
    result = await db.execute(
        select(WorkCardComment)
        .where(WorkCardComment.work_card_id == work_card_id)
        .order_by(WorkCardComment.created_at.asc())
    )
    return result.scalars().all()
