"""
WorkCard Service — business logic layer.
"""
import hashlib
import uuid
from datetime import datetime, timezone

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from app.core.exceptions import bad_request, not_found, forbidden
from app.db.repository import BaseRepository
from app.models.enums import WorkCardStatus, SLAStatus, ApprovalStatus, UserRole
from app.models.user import User
from app.models.work_card import WorkCard, WorkCardComment
from app.schemas.work_card import WorkCardCreate, WorkCardUpdate, WorkCardStatusUpdate

# Role yang dianggap sebagai "privileged" — bisa manage work card milik siapapun
_PRIVILEGED = (UserRole.SUPER_ADMIN, UserRole.ADMIN, UserRole.MANAGER)


class WorkCardRepository(BaseRepository[WorkCard]):
    """Repo khusus WorkCard dengan query tambahan."""

    async def get_with_relations(self, id: uuid.UUID) -> WorkCard | None:
        result = await self.db.execute(
            select(WorkCard)
            .options(
                selectinload(WorkCard.assignee),
                selectinload(WorkCard.created_by),
                selectinload(WorkCard.sub_tasks),
                selectinload(WorkCard.comments),
                selectinload(WorkCard.kpi_indicator),
            )
            .where(WorkCard.id == id, WorkCard.is_deleted == False)
        )
        return result.scalar_one_or_none()

    async def get_by_assignee(self, user_id: uuid.UUID) -> list[WorkCard]:
        result = await self.db.execute(
            select(WorkCard)
            .options(selectinload(WorkCard.assignee))
            .where(WorkCard.assignee_id == user_id, WorkCard.is_deleted == False)
            .order_by(WorkCard.planned_end.asc())
        )
        return list(result.scalars().all())

    async def get_overdue(self) -> list[WorkCard]:
        now = datetime.now(timezone.utc)
        result = await self.db.execute(
            select(WorkCard).where(
                WorkCard.planned_end < now,
                WorkCard.status.notin_([WorkCardStatus.DONE, WorkCardStatus.CANCELLED]),
                WorkCard.is_deleted == False,
            )
        )
        return list(result.scalars().all())


class WorkCardService:
    def __init__(self, db: AsyncSession):
        self.db = db
        self.repo = WorkCardRepository(WorkCard, db)

    def _generate_card_number(self) -> str:
        """Format: WC-YYYYMM-XXXX"""
        now = datetime.now(timezone.utc)
        suffix = hashlib.md5(str(uuid.uuid4()).encode()).hexdigest()[:4].upper()
        return f"WC-{now.strftime('%Y%m')}-{suffix}"

    async def create(self, data: WorkCardCreate, created_by_id: uuid.UUID) -> WorkCard:
        # Validasi parent ada
        if data.parent_id:
            parent = await self.repo.get(data.parent_id)
            if not parent:
                raise not_found("Parent WorkCard", data.parent_id)

        return await self.repo.create({
            **data.model_dump(),
            "card_number": self._generate_card_number(),
            "created_by_id": created_by_id,
            "status": WorkCardStatus.DRAFT,
            "sla_status": SLAStatus.ON_TRACK,
            "approval_status": ApprovalStatus.PENDING,
            "progress_pct": 0,
        })

    async def get_or_404(self, id: uuid.UUID) -> WorkCard:
        wc = await self.repo.get_with_relations(id)
        if not wc:
            raise not_found("WorkCard", id)
        return wc

    async def update(self, id: uuid.UUID, data: WorkCardUpdate, current_user: User) -> WorkCard:
        wc = await self.repo.get(id)
        if not wc:
            raise not_found("WorkCard", id)
        if wc.status in (WorkCardStatus.DONE, WorkCardStatus.CANCELLED):
            raise bad_request("Tidak bisa mengedit WorkCard yang sudah DONE/CANCELLED")

        is_owner = wc.created_by_id == current_user.id or wc.assignee_id == current_user.id
        if not is_owner and current_user.role not in _PRIVILEGED:
            raise forbidden("Hanya pemilik atau manager yang dapat mengedit work card ini")

        return await self.repo.update(wc, data.model_dump(exclude_unset=True))

    async def change_status(
        self, id: uuid.UUID, data: WorkCardStatusUpdate, current_user: User
    ) -> WorkCard:
        wc = await self.repo.get(id)
        if not wc:
            raise not_found("WorkCard", id)

        is_owner = wc.created_by_id == current_user.id or wc.assignee_id == current_user.id
        if not is_owner and current_user.role not in _PRIVILEGED:
            raise forbidden("Hanya pemilik atau manager yang dapat mengubah status work card ini")

        # Validasi state machine transisi
        allowed_transitions = {
            WorkCardStatus.DRAFT: [WorkCardStatus.ASSIGNED, WorkCardStatus.CANCELLED],
            WorkCardStatus.ASSIGNED: [WorkCardStatus.IN_PROGRESS, WorkCardStatus.CANCELLED],
            WorkCardStatus.IN_PROGRESS: [WorkCardStatus.REVIEW, WorkCardStatus.CANCELLED],
            WorkCardStatus.REVIEW: [WorkCardStatus.DONE, WorkCardStatus.IN_PROGRESS],
            WorkCardStatus.OVERDUE: [WorkCardStatus.IN_PROGRESS, WorkCardStatus.CANCELLED],
        }

        allowed = allowed_transitions.get(wc.status, [])
        if data.status not in allowed:
            raise bad_request(
                f"Transisi status dari '{wc.status}' ke '{data.status}' tidak diizinkan. "
                f"Status yang bisa dipilih: {[s.value for s in allowed]}"
            )

        update_payload: dict = {"status": data.status}

        if data.status == WorkCardStatus.IN_PROGRESS and not wc.actual_start:
            update_payload["actual_start"] = datetime.now(timezone.utc)
        if data.status == WorkCardStatus.DONE:
            update_payload["actual_end"] = datetime.now(timezone.utc)
            update_payload["progress_pct"] = 100

        return await self.repo.update(wc, update_payload)

    async def update_sla_statuses(self) -> int:
        """
        Dipanggil oleh scheduler (Celery beat) secara periodik.
        Update SLA status semua work card yang aktif.
        Returns: jumlah record yang di-update.
        """
        now = datetime.now(timezone.utc)
        active_cards_result = await self.db.execute(
            select(WorkCard).where(
                WorkCard.status.notin_([WorkCardStatus.DONE, WorkCardStatus.CANCELLED]),
                WorkCard.is_deleted == False,
            )
        )
        active_cards = list(active_cards_result.scalars().all())

        updated = 0
        for card in active_cards:
            total_duration = (card.planned_end - card.planned_start).total_seconds()
            if total_duration <= 0:
                continue
            elapsed = (now - card.planned_start).total_seconds()
            usage_ratio = elapsed / total_duration

            if now > card.planned_end:
                new_sla = SLAStatus.BREACHED
                new_status = WorkCardStatus.OVERDUE
            elif usage_ratio >= 0.75:
                new_sla = SLAStatus.AT_RISK
                new_status = card.status
            else:
                new_sla = SLAStatus.ON_TRACK
                new_status = card.status

            if card.sla_status != new_sla or card.status != new_status:
                card.sla_status = new_sla
                card.status = new_status
                self.db.add(card)
                updated += 1

        await self.db.flush()
        return updated

    async def add_comment(
        self, work_card_id: uuid.UUID, content: str, author_id: uuid.UUID,
        parent_comment_id: uuid.UUID | None = None
    ) -> WorkCardComment:
        if not await self.repo.exists(work_card_id):
            raise not_found("WorkCard", work_card_id)

        comment = WorkCardComment(
            work_card_id=work_card_id,
            author_id=author_id,
            content=content,
            parent_comment_id=parent_comment_id,
        )
        self.db.add(comment)
        await self.db.flush()
        await self.db.refresh(comment)
        return comment

    async def soft_delete(self, id: uuid.UUID, current_user: User) -> None:
        wc = await self.repo.get(id)
        if not wc:
            raise not_found("WorkCard", id)

        if wc.created_by_id != current_user.id and current_user.role not in _PRIVILEGED:
            raise forbidden("Hanya pembuat atau manager yang dapat menghapus work card ini")

        await self.repo.update(wc, {
            "is_deleted": True,
            "deleted_at": datetime.now(timezone.utc),
        })
