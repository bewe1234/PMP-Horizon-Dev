"""
Dependency Engine Service — execution graph, topological sort, cycle detection.
"""
import uuid
from collections import defaultdict, deque

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.exceptions import bad_request, not_found
from app.models.dependency import WorkCardDependency
from app.models.enums import DependencyType
from app.models.work_card import WorkCard


class DependencyService:
    def __init__(self, db: AsyncSession):
        self.db = db

    async def add_dependency(
        self,
        predecessor_id: uuid.UUID,
        successor_id: uuid.UUID,
        dep_type: DependencyType = DependencyType.FINISH_TO_START,
        lag_days: int = 0,
    ) -> WorkCardDependency:
        # Self-loop check
        if predecessor_id == successor_id:
            raise bad_request("Work card tidak bisa bergantung pada dirinya sendiri")

        # Duplicate check
        existing = await self.db.execute(
            select(WorkCardDependency).where(
                WorkCardDependency.predecessor_id == predecessor_id,
                WorkCardDependency.successor_id == successor_id,
            )
        )
        if existing.scalar_one_or_none():
            raise bad_request("Dependency ini sudah ada")

        # Cycle detection sebelum insert
        if await self._would_create_cycle(predecessor_id, successor_id):
            raise bad_request(
                "Menambahkan dependency ini akan membuat circular dependency (cycle)"
            )

        dep = WorkCardDependency(
            predecessor_id=predecessor_id,
            successor_id=successor_id,
            dependency_type=dep_type,
            lag_days=lag_days,
        )
        self.db.add(dep)
        await self.db.flush()
        await self.db.refresh(dep)
        return dep

    async def remove_dependency(self, predecessor_id: uuid.UUID, successor_id: uuid.UUID) -> None:
        result = await self.db.execute(
            select(WorkCardDependency).where(
                WorkCardDependency.predecessor_id == predecessor_id,
                WorkCardDependency.successor_id == successor_id,
            )
        )
        dep = result.scalar_one_or_none()
        if not dep:
            raise not_found("Dependency")
        await self.db.delete(dep)
        await self.db.flush()

    async def get_execution_order(self, card_ids: list[uuid.UUID]) -> list[uuid.UUID]:
        """
        Topological sort (Kahn's algorithm) — mengembalikan urutan eksekusi.
        Hanya mempertimbangkan dependency di antara card_ids yang diberikan.
        """
        id_set = set(card_ids)

        result = await self.db.execute(
            select(WorkCardDependency).where(
                WorkCardDependency.predecessor_id.in_(id_set),
                WorkCardDependency.successor_id.in_(id_set),
            )
        )
        deps = result.scalars().all()

        # Build graph
        in_degree: dict[uuid.UUID, int] = defaultdict(int)
        adj: dict[uuid.UUID, list[uuid.UUID]] = defaultdict(list)

        for card_id in card_ids:
            if card_id not in in_degree:
                in_degree[card_id] = 0

        for dep in deps:
            adj[dep.predecessor_id].append(dep.successor_id)
            in_degree[dep.successor_id] += 1

        # BFS topological sort
        queue = deque([nid for nid, deg in in_degree.items() if deg == 0])
        order: list[uuid.UUID] = []

        while queue:
            node = queue.popleft()
            order.append(node)
            for neighbor in adj[node]:
                in_degree[neighbor] -= 1
                if in_degree[neighbor] == 0:
                    queue.append(neighbor)

        if len(order) != len(card_ids):
            raise bad_request("Detected circular dependency dalam execution graph")

        return order

    async def _would_create_cycle(self, new_pred: uuid.UUID, new_succ: uuid.UUID) -> bool:
        """
        DFS dari new_succ: apakah bisa mencapai new_pred?
        Jika ya → menambahkan new_pred→new_succ akan membuat cycle.
        """
        result = await self.db.execute(select(WorkCardDependency))
        all_deps = result.scalars().all()

        adj: dict[uuid.UUID, list[uuid.UUID]] = defaultdict(list)
        for dep in all_deps:
            adj[dep.predecessor_id].append(dep.successor_id)

        # DFS dari new_succ
        visited = set()
        stack = [new_succ]
        while stack:
            node = stack.pop()
            if node == new_pred:
                return True
            if node not in visited:
                visited.add(node)
                stack.extend(adj[node])
        return False

    async def get_card_dependencies(self, card_id: uuid.UUID) -> dict:
        """Return predecessors dan successors dari satu card."""
        pred_result = await self.db.execute(
            select(WorkCardDependency).where(WorkCardDependency.successor_id == card_id)
        )
        succ_result = await self.db.execute(
            select(WorkCardDependency).where(WorkCardDependency.predecessor_id == card_id)
        )
        predecessors = pred_result.scalars().all()
        successors = succ_result.scalars().all()

        return {
            "predecessors": [
                {"id": d.predecessor_id, "type": d.dependency_type, "lag_days": d.lag_days}
                for d in predecessors
            ],
            "successors": [
                {"id": d.successor_id, "type": d.dependency_type, "lag_days": d.lag_days}
                for d in successors
            ],
        }
