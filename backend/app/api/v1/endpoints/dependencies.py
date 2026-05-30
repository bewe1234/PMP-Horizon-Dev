from uuid import UUID

from fastapi import APIRouter, Depends
from pydantic import BaseModel
from sqlalchemy.ext.asyncio import AsyncSession

from app.db.session import get_db
from app.models.enums import DependencyType
from app.models.user import User
from app.schemas.base import BaseSchema
from app.services.auth_service import get_current_active_user
from app.services.dependency_service import DependencyService

router = APIRouter(prefix="/dependencies", tags=["Dependency Engine"])


class AddDependencyRequest(BaseSchema):
    predecessor_id: UUID
    successor_id: UUID
    dependency_type: DependencyType = DependencyType.FINISH_TO_START
    lag_days: int = 0


class ExecutionOrderRequest(BaseModel):
    card_ids: list[UUID]


@router.post("", status_code=201)
async def add_dependency(
    data: AddDependencyRequest,
    db: AsyncSession = Depends(get_db),
    _: User = Depends(get_current_active_user),
):
    svc = DependencyService(db)
    dep = await svc.add_dependency(
        data.predecessor_id, data.successor_id, data.dependency_type, data.lag_days
    )
    return {
        "predecessor_id": str(dep.predecessor_id),
        "successor_id": str(dep.successor_id),
        "dependency_type": dep.dependency_type,
        "lag_days": dep.lag_days,
    }


@router.delete("")
async def remove_dependency(
    predecessor_id: UUID,
    successor_id: UUID,
    db: AsyncSession = Depends(get_db),
    _: User = Depends(get_current_active_user),
):
    svc = DependencyService(db)
    await svc.remove_dependency(predecessor_id, successor_id)
    return {"message": "Dependency berhasil dihapus"}


@router.get("/card/{work_card_id}")
async def get_card_dependencies(
    work_card_id: UUID,
    db: AsyncSession = Depends(get_db),
    _: User = Depends(get_current_active_user),
):
    svc = DependencyService(db)
    return await svc.get_card_dependencies(work_card_id)


@router.post("/execution-order")
async def get_execution_order(
    data: ExecutionOrderRequest,
    db: AsyncSession = Depends(get_db),
    _: User = Depends(get_current_active_user),
):
    """
    Mengembalikan urutan eksekusi work cards berdasarkan dependency graph.
    Menggunakan topological sort (Kahn's algorithm).
    """
    svc = DependencyService(db)
    order = await svc.get_execution_order(data.card_ids)
    return {"execution_order": [str(id) for id in order]}
