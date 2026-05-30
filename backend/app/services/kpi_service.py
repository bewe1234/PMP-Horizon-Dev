"""
KPI Service — scoring, dashboard, analytics.
"""
import uuid
from datetime import date
from decimal import Decimal

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.exceptions import bad_request, not_found
from app.db.repository import BaseRepository
from app.models.enums import KPIScoreStatus
from app.models.kpi import KPIIndicator, KPITarget, KPIScore
from app.schemas.kpi import (
    KPIIndicatorCreate, KPIIndicatorUpdate,
    KPITargetCreate, KPIScoreCreate,
    KPIDashboard, KPIScoreResponse
)


class KPIService:
    def __init__(self, db: AsyncSession):
        self.db = db
        self.indicator_repo = BaseRepository(KPIIndicator, db)
        self.target_repo = BaseRepository(KPITarget, db)
        self.score_repo = BaseRepository(KPIScore, db)

    # ── Indicators ──────────────────────────────────────────────────────────

    async def create_indicator(self, data: KPIIndicatorCreate) -> KPIIndicator:
        # Pastikan kode unik
        existing = await self.db.execute(
            select(KPIIndicator).where(KPIIndicator.code == data.code)
        )
        if existing.scalar_one_or_none():
            raise bad_request(f"KPI indicator dengan kode '{data.code}' sudah ada")
        return await self.indicator_repo.create(data.model_dump())

    async def get_indicator_or_404(self, id: uuid.UUID) -> KPIIndicator:
        ind = await self.indicator_repo.get(id)
        if not ind:
            raise not_found("KPIIndicator", id)
        return ind

    async def update_indicator(self, id: uuid.UUID, data: KPIIndicatorUpdate) -> KPIIndicator:
        ind = await self.get_indicator_or_404(id)
        return await self.indicator_repo.update(ind, data.model_dump(exclude_unset=True))

    # ── Targets ─────────────────────────────────────────────────────────────

    async def create_target(self, data: KPITargetCreate) -> KPITarget:
        if not data.user_id and not data.division_id:
            raise bad_request("Salah satu dari user_id atau division_id harus diisi")
        return await self.target_repo.create(data.model_dump())

    async def get_target_or_404(self, id: uuid.UUID) -> KPITarget:
        t = await self.target_repo.get(id)
        if not t:
            raise not_found("KPITarget", id)
        return t

    # ── Scores ──────────────────────────────────────────────────────────────

    async def submit_score(self, data: KPIScoreCreate) -> KPIScore:
        target = await self.get_target_or_404(data.target_id)
        indicator = await self.get_indicator_or_404(data.indicator_id)

        # Hitung achievement %
        if target.target_value == 0:
            raise bad_request("Target value tidak boleh 0")

        achievement_pct = (data.actual_value / target.target_value * 100).quantize(Decimal("0.01"))
        weighted_score = (achievement_pct * indicator.weight / 100).quantize(Decimal("0.01"))
        status = KPIScore.compute_status(achievement_pct)

        return await self.score_repo.create({
            "indicator_id": data.indicator_id,
            "target_id": data.target_id,
            "user_id": data.user_id,
            "actual_value": data.actual_value,
            "achievement_pct": achievement_pct,
            "weighted_score": weighted_score,
            "status": status,
            "evidence_url": data.evidence_url,
            "notes": data.notes,
            "scored_date": data.scored_date,
        })

    async def get_user_dashboard(
        self,
        user_id: uuid.UUID,
        period_year: int,
        period_number: int,
    ) -> KPIDashboard:
        """Agregasi KPI dashboard untuk 1 user 1 periode."""
        # Ambil semua target user periode ini
        targets_result = await self.db.execute(
            select(KPITarget).where(
                KPITarget.user_id == user_id,
                KPITarget.period_year == period_year,
                KPITarget.period_number == period_number,
            )
        )
        targets = targets_result.scalars().all()
        target_ids = [t.id for t in targets]

        if not target_ids:
            from app.models.enums import KPIPeriod
            return KPIDashboard(
                user_id=user_id,
                period_year=period_year,
                period_number=period_number,
                period=KPIPeriod.MONTHLY,
                total_indicators=0,
                exceed_count=0,
                achieve_count=0,
                below_count=0,
                critical_count=0,
                overall_score=Decimal("0"),
                scores=[],
            )

        scores_result = await self.db.execute(
            select(KPIScore).where(KPIScore.target_id.in_(target_ids))
        )
        scores = list(scores_result.scalars().all())

        exceed = sum(1 for s in scores if s.status == KPIScoreStatus.EXCEED)
        achieve = sum(1 for s in scores if s.status == KPIScoreStatus.ACHIEVE)
        below = sum(1 for s in scores if s.status == KPIScoreStatus.BELOW)
        critical = sum(1 for s in scores if s.status == KPIScoreStatus.CRITICAL)

        overall = (
            sum(s.weighted_score for s in scores) / len(scores)
            if scores else Decimal("0")
        ).quantize(Decimal("0.01"))

        period = targets[0].period if targets else None
        from app.models.enums import KPIPeriod

        return KPIDashboard(
            user_id=user_id,
            period_year=period_year,
            period_number=period_number,
            period=period or KPIPeriod.MONTHLY,
            total_indicators=len(targets),
            exceed_count=exceed,
            achieve_count=achieve,
            below_count=below,
            critical_count=critical,
            overall_score=overall,
            scores=[KPIScoreResponse.model_validate(s) for s in scores],
        )
