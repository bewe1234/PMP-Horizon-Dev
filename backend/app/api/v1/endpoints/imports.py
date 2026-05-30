"""
imports.py
FastAPI endpoints untuk bulk import dan template download.

Routes:
  GET  /import/template/{resource}   → download Excel template (no auth required)
  POST /import/{resource}            → upload Excel, bulk import  (ADMIN/SUPER_ADMIN)
  GET  /export/{resource}            → export current data        (authenticated)
"""

from io import BytesIO

from fastapi import APIRouter, Depends, HTTPException, UploadFile, status
from fastapi.responses import StreamingResponse
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.db.session import get_db
from app.models.enums import UserRole
from app.models.user import User
from app.schemas.imports import ImportResult
from app.services.auth_service import get_current_active_user, require_roles
from app.services.import_service import VALID_RESOURCES, run_import
from app.services.template_builder import (
    RESOURCE_FILENAMES,
    RESOURCE_LABELS,
    build_template_bytes,
)

router = APIRouter(prefix="/import", tags=["Import / Export"])

_XLSX_MIME = "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet"
_MAX_UPLOAD_MB = 10
_MAX_UPLOAD_BYTES = _MAX_UPLOAD_MB * 1024 * 1024


# ── List available resources ──────────────────────────────────────────────────

@router.get("", summary="Daftar resource yang bisa di-import")
async def list_importable_resources():
    """Kembalikan daftar resource yang mendukung bulk import beserta label."""
    return [
        {
            "resource": r,
            "label": RESOURCE_LABELS.get(r, r),
            "template_url": f"/api/v1/import/template/{r}",
            "import_url": f"/api/v1/import/{r}",
        }
        for r in sorted(VALID_RESOURCES)
    ]


# ── Template download ─────────────────────────────────────────────────────────

@router.get(
    "/template/{resource}",
    summary="Download template Excel untuk bulk import",
    response_class=StreamingResponse,
    responses={
        200: {"content": {_XLSX_MIME: {}}, "description": "File template Excel"},
        404: {"description": "Resource tidak dikenali"},
    },
)
async def download_template(resource: str):
    """
    Download template Excel kosong untuk resource yang dipilih.
    Template sudah berisi nama kolom API yang tepat, deskripsi, dan contoh data.
    Tidak memerlukan autentikasi — bisa langsung diakses.
    """
    if resource not in VALID_RESOURCES:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Resource '{resource}' tidak dikenali. Resource tersedia: {sorted(VALID_RESOURCES)}",
        )

    try:
        xls_bytes = build_template_bytes(resource)
    except Exception as exc:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Gagal membuat template: {exc}",
        )

    filename = RESOURCE_FILENAMES.get(resource, f"TEMPLATE_{resource.upper()}.xlsx")
    return StreamingResponse(
        BytesIO(xls_bytes),
        media_type=_XLSX_MIME,
        headers={"Content-Disposition": f'attachment; filename="{filename}"'},
    )


# ── Bulk import ───────────────────────────────────────────────────────────────

@router.post(
    "/{resource}",
    response_model=ImportResult,
    status_code=status.HTTP_200_OK,
    summary="Upload Excel dan import data massal",
)
async def bulk_import(
    resource: str,
    file: UploadFile,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(require_roles(UserRole.SUPER_ADMIN, UserRole.ADMIN)),
):
    """
    Upload file Excel yang sudah diisi menggunakan template yang disediakan.

    - **resource**: slug resource (divisions, positions, users, kpi-indicators, kpi-targets, rkap, work-cards)
    - **file**: file .xlsx (maks 10 MB)

    Respon berisi jumlah baris berhasil di-import, dilewati, dan error per baris.
    Baris yang valid tetap di-import meskipun ada baris lain yang error (lenient mode).
    """
    if resource not in VALID_RESOURCES:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Resource '{resource}' tidak dikenali. Resource tersedia: {sorted(VALID_RESOURCES)}",
        )

    # Validate file extension
    if not file.filename or not file.filename.lower().endswith(".xlsx"):
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            detail="Hanya file .xlsx yang diterima",
        )

    # Read and size-check
    file_bytes = await file.read()
    if len(file_bytes) > _MAX_UPLOAD_BYTES:
        raise HTTPException(
            status_code=status.HTTP_413_REQUEST_ENTITY_TOO_LARGE,
            detail=f"Ukuran file melebihi batas {_MAX_UPLOAD_MB} MB",
        )
    if len(file_bytes) == 0:
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            detail="File kosong",
        )

    try:
        result = await run_import(
            resource=resource,
            file_bytes=file_bytes,
            db=db,
            current_user_id=current_user.id,
        )
    except ValueError as exc:
        raise HTTPException(status_code=status.HTTP_422_UNPROCESSABLE_ENTITY, detail=str(exc))
    except Exception as exc:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Import gagal: {exc}",
        )

    # get_db() dependency commits the outer transaction on normal return.
    return result
