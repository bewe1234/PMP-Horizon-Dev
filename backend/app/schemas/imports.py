"""Pydantic schemas untuk bulk import / export Excel."""
from datetime import datetime
from typing import Any
from uuid import UUID, uuid4

from pydantic import BaseModel, Field


class ImportRowError(BaseModel):
    row: int
    field: str | None = None
    value: str | None = None
    message: str


class ImportResult(BaseModel):
    import_id: str = Field(default_factory=lambda: str(uuid4()))
    resource: str
    total_rows: int
    imported: int
    skipped: int
    errors: list[ImportRowError] = []
    imported_at: datetime = Field(default_factory=datetime.utcnow)

    @property
    def success(self) -> bool:
        return len(self.errors) == 0 and self.imported > 0


class ExportResult(BaseModel):
    resource: str
    total_rows: int
    exported_at: datetime = Field(default_factory=datetime.utcnow)
