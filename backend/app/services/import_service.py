"""
import_service.py
Parses uploaded Excel files and performs bulk DB insert.

Template layout (1-indexed):
  Row 3  : Column headers  (exact API field names / friendly aliases)
  Row 4  : Descriptions    (skipped)
  Row 5  : Examples        (skipped)
  Row 6+ : Data rows

Friendly aliases resolved to UUIDs:
  parent_code           → Division.code  → parent_id
  division_code         → Division.code  → division_id
  position_code         → Position.code  → position_id
  manager_employee_id   → User.employee_id → manager_id
  owner_division_code   → Division.code  → owner_division_id
  indicator_code        → KPIIndicator.code → indicator_id
  kpi_indicator_code    → KPIIndicator.code → kpi_indicator_id
  employee_id (target)  → User.employee_id → user_id
  rkap_year             → RKAP.year      → rkap_id
  assignee_employee_id  → User.employee_id → assignee_id

Row isolation: each data row runs inside a SAVEPOINT so a single bad row
does not roll back previously committed rows.
"""

from __future__ import annotations

import hashlib
import uuid as _uuid_module
from datetime import datetime, timezone
from decimal import Decimal, InvalidOperation
from io import BytesIO
from typing import Any

from openpyxl import load_workbook
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.security import hash_password
from app.models.enums import (
    ApprovalStatus,
    KPICategory,
    KPIPeriod,
    KPIType,
    ProjectType,
    SLAStatus,
    UserRole,
    WorkCardPriority,
    WorkCardStatus,
)
from app.models.kpi import KPIIndicator, KPITarget
from app.models.rkap import RKAP, RKAPItem
from app.models.user import Division, Position, User
from app.models.work_card import WorkCard
from app.schemas.imports import ImportResult, ImportRowError

HEADER_ROW = 3
DATA_START  = 6

# ── Primitive helpers ─────────────────────────────────────────────────────────

def _read_headers(ws) -> list[str]:
    headers: list[str] = []
    for cell in ws[HEADER_ROW]:
        val = cell.value
        if val is None:
            break
        name = str(val).strip().rstrip("*").strip()
        if name:
            headers.append(name)
        else:
            break
    return headers


def _row_to_dict(ws, row_num: int, headers: list[str]) -> dict[str, Any]:
    return {
        key: ws.cell(row=row_num, column=ci).value
        for ci, key in enumerate(headers, start=1)
    }


def _is_empty(row_dict: dict) -> bool:
    return all(
        v is None or (isinstance(v, str) and v.strip() == "")
        for v in row_dict.values()
    )


def _str(val) -> str | None:
    if val is None:
        return None
    s = str(val).strip()
    return s if s else None


def _require_str(val, field: str) -> str:
    s = _str(val)
    if not s:
        raise ValueError(f"Kolom '{field}' wajib diisi")
    return s


def _int(val, field: str) -> int:
    try:
        return int(val)
    except (TypeError, ValueError):
        raise ValueError(f"Nilai '{val}' bukan integer valid untuk kolom '{field}'")


def _decimal(val, field: str) -> Decimal:
    try:
        return Decimal(str(val))
    except (InvalidOperation, TypeError):
        raise ValueError(f"Nilai '{val}' bukan angka desimal valid untuk kolom '{field}'")


def _opt_decimal(val, field: str) -> Decimal | None:
    if val is None or (isinstance(val, str) and val.strip() == ""):
        return None
    return _decimal(val, field)


def _parse_dt(val, field: str) -> datetime:
    if isinstance(val, datetime):
        return val
    if val is None:
        raise ValueError(f"Kolom '{field}' wajib diisi")
    s = str(val).strip()
    for fmt in ("%Y-%m-%d %H:%M", "%Y-%m-%d %H:%M:%S", "%Y-%m-%d"):
        try:
            return datetime.strptime(s, fmt)
        except ValueError:
            continue
    raise ValueError(
        f"Format tanggal '{s}' tidak valid untuk '{field}'. Gunakan: YYYY-MM-DD HH:MM"
    )


# ── DB lookup helpers ─────────────────────────────────────────────────────────

async def _div_id(code: str | None, db: AsyncSession, field: str = "division_code"):
    if not code:
        return None
    r = await db.execute(select(Division).where(Division.code == code.strip()))
    obj = r.scalar_one_or_none()
    if not obj:
        raise ValueError(f"Divisi dengan kode '{code}' tidak ditemukan (kolom {field})")
    return obj.id


async def _pos_id(code: str | None, db: AsyncSession):
    if not code:
        return None
    r = await db.execute(select(Position).where(Position.code == code.strip()))
    obj = r.scalar_one_or_none()
    if not obj:
        raise ValueError(f"Jabatan dengan kode '{code}' tidak ditemukan (kolom position_code)")
    return obj.id


async def _user_id_from_emp(emp_id: str | None, db: AsyncSession, field: str = "employee_id"):
    if not emp_id:
        return None
    r = await db.execute(
        select(User).where(User.employee_id == emp_id.strip(), User.is_deleted == False)
    )
    obj = r.scalar_one_or_none()
    if not obj:
        raise ValueError(f"Karyawan '{emp_id}' tidak ditemukan (kolom {field})")
    return obj.id


async def _kpi_id(code: str | None, db: AsyncSession, field: str = "indicator_code"):
    if not code:
        return None
    r = await db.execute(select(KPIIndicator).where(KPIIndicator.code == code.strip()))
    obj = r.scalar_one_or_none()
    if not obj:
        raise ValueError(f"KPI Indikator '{code}' tidak ditemukan (kolom {field})")
    return obj.id


async def _rkap_id(year: int, db: AsyncSession):
    r = await db.execute(select(RKAP).where(RKAP.year == year))
    obj = r.scalar_one_or_none()
    if not obj:
        raise ValueError(f"RKAP tahun {year} tidak ditemukan. Upload RKAP_HEADER terlebih dahulu.")
    return obj.id


def _gen_card_number() -> str:
    now = datetime.now(timezone.utc)
    suffix = hashlib.md5(str(_uuid_module.uuid4()).encode()).hexdigest()[:4].upper()
    return f"WC-{now.strftime('%Y%m')}-{suffix}"


# ── Import functions ──────────────────────────────────────────────────────────

async def import_divisions(file_bytes: bytes, db: AsyncSession) -> ImportResult:
    wb = load_workbook(BytesIO(file_bytes), data_only=True)
    ws = wb.active
    headers = _read_headers(ws)

    imported = skipped = 0
    errors: list[ImportRowError] = []

    for row_num in range(DATA_START, ws.max_row + 1):
        row = _row_to_dict(ws, row_num, headers)
        if _is_empty(row):
            skipped += 1
            continue
        try:
            async with db.begin_nested():
                name      = _require_str(row.get("name"), "name")
                code      = _require_str(row.get("code"), "code")
                desc      = _str(row.get("description"))
                parent_id = await _div_id(_str(row.get("parent_code")), db, "parent_code")
                db.add(Division(name=name, code=code, description=desc, parent_id=parent_id))
            imported += 1
        except Exception as exc:
            errors.append(ImportRowError(row=row_num, message=str(exc)))

    return ImportResult(
        resource="divisions",
        total_rows=imported + skipped + len(errors),
        imported=imported, skipped=skipped, errors=errors,
    )


async def import_positions(file_bytes: bytes, db: AsyncSession) -> ImportResult:
    wb = load_workbook(BytesIO(file_bytes), data_only=True)
    ws = wb.active
    headers = _read_headers(ws)

    imported = skipped = 0
    errors: list[ImportRowError] = []

    for row_num in range(DATA_START, ws.max_row + 1):
        row = _row_to_dict(ws, row_num, headers)
        if _is_empty(row):
            skipped += 1
            continue
        try:
            async with db.begin_nested():
                title       = _require_str(row.get("title"), "title")
                code        = _require_str(row.get("code"), "code")
                level       = _int(row.get("level") or 1, "level")
                division_id = await _div_id(_require_str(row.get("division_code"), "division_code"), db)
                db.add(Position(title=title, code=code, level=level, division_id=division_id))
            imported += 1
        except Exception as exc:
            errors.append(ImportRowError(row=row_num, message=str(exc)))

    return ImportResult(
        resource="positions",
        total_rows=imported + skipped + len(errors),
        imported=imported, skipped=skipped, errors=errors,
    )


async def import_users(file_bytes: bytes, db: AsyncSession) -> ImportResult:
    wb = load_workbook(BytesIO(file_bytes), data_only=True)
    ws = wb.active
    headers = _read_headers(ws)

    imported = skipped = 0
    errors: list[ImportRowError] = []

    for row_num in range(DATA_START, ws.max_row + 1):
        row = _row_to_dict(ws, row_num, headers)
        if _is_empty(row):
            skipped += 1
            continue
        try:
            async with db.begin_nested():
                employee_id = _require_str(row.get("employee_id"), "employee_id")
                full_name   = _require_str(row.get("full_name"), "full_name")
                email       = _require_str(row.get("email"), "email")
                password    = _require_str(row.get("password"), "password")
                if len(password) < 8:
                    raise ValueError("Password minimal 8 karakter")

                role_raw = _str(row.get("role")) or "employee"
                try:
                    role = UserRole(role_raw)
                except ValueError:
                    raise ValueError(f"Role '{role_raw}' tidak valid. Pilih: super_admin, admin, manager, employee, viewer")

                phone       = _str(row.get("phone"))
                division_id = await _div_id(_str(row.get("division_code")), db)
                position_id = await _pos_id(_str(row.get("position_code")), db)
                manager_id  = await _user_id_from_emp(_str(row.get("manager_employee_id")), db, "manager_employee_id")

                # Duplicate checks
                dup_email = await db.execute(select(User).where(User.email == email))
                if dup_email.scalar_one_or_none():
                    raise ValueError(f"Email '{email}' sudah terdaftar")
                dup_emp = await db.execute(select(User).where(User.employee_id == employee_id))
                if dup_emp.scalar_one_or_none():
                    raise ValueError(f"Employee ID '{employee_id}' sudah terdaftar")

                db.add(User(
                    employee_id=employee_id,
                    full_name=full_name,
                    email=email,
                    hashed_password=hash_password(password),
                    role=role,
                    phone=phone,
                    division_id=division_id,
                    position_id=position_id,
                    manager_id=manager_id,
                    is_active=True,
                ))
            imported += 1
        except Exception as exc:
            errors.append(ImportRowError(row=row_num, message=str(exc)))

    return ImportResult(
        resource="users",
        total_rows=imported + skipped + len(errors),
        imported=imported, skipped=skipped, errors=errors,
    )


async def import_kpi_indicators(file_bytes: bytes, db: AsyncSession) -> ImportResult:
    wb = load_workbook(BytesIO(file_bytes), data_only=True)
    ws = wb.active
    headers = _read_headers(ws)

    imported = skipped = 0
    errors: list[ImportRowError] = []

    for row_num in range(DATA_START, ws.max_row + 1):
        row = _row_to_dict(ws, row_num, headers)
        if _is_empty(row):
            skipped += 1
            continue
        try:
            async with db.begin_nested():
                code = _require_str(row.get("code"), "code")
                name = _require_str(row.get("name"), "name")
                desc = _str(row.get("description"))

                cat_raw = _require_str(row.get("category"), "category")
                try:
                    category = KPICategory(cat_raw)
                except ValueError:
                    raise ValueError(
                        f"Kategori '{cat_raw}' tidak valid. Pilih: financial, customer, internal_process, learning_growth"
                    )

                type_raw = _str(row.get("kpi_type")) or "quantitative"
                try:
                    kpi_type = KPIType(type_raw)
                except ValueError:
                    raise ValueError(f"kpi_type '{type_raw}' tidak valid. Pilih: quantitative, qualitative")

                unit   = _str(row.get("unit"))
                weight = _decimal(row.get("weight") if row.get("weight") is not None else "1.0", "weight")
                owner_div_id = await _div_id(_str(row.get("owner_division_code")), db, "owner_division_code")

                dup = await db.execute(select(KPIIndicator).where(KPIIndicator.code == code))
                if dup.scalar_one_or_none():
                    raise ValueError(f"Kode KPI '{code}' sudah ada")

                db.add(KPIIndicator(
                    code=code, name=name, description=desc,
                    category=category, kpi_type=kpi_type,
                    unit=unit, weight=weight,
                    owner_division_id=owner_div_id,
                    is_active=True,
                ))
            imported += 1
        except Exception as exc:
            errors.append(ImportRowError(row=row_num, message=str(exc)))

    return ImportResult(
        resource="kpi-indicators",
        total_rows=imported + skipped + len(errors),
        imported=imported, skipped=skipped, errors=errors,
    )


async def import_kpi_targets(file_bytes: bytes, db: AsyncSession) -> ImportResult:
    wb = load_workbook(BytesIO(file_bytes), data_only=True)
    ws = wb.active
    headers = _read_headers(ws)

    imported = skipped = 0
    errors: list[ImportRowError] = []

    for row_num in range(DATA_START, ws.max_row + 1):
        row = _row_to_dict(ws, row_num, headers)
        if _is_empty(row):
            skipped += 1
            continue
        try:
            async with db.begin_nested():
                indicator_id = await _kpi_id(
                    _require_str(row.get("indicator_code"), "indicator_code"), db
                )

                period_raw = _require_str(row.get("period"), "period")
                try:
                    period = KPIPeriod(period_raw)
                except ValueError:
                    raise ValueError(
                        f"Periode '{period_raw}' tidak valid. Pilih: monthly, quarterly, semester, annual"
                    )

                period_year   = _int(_require_str(row.get("period_year"), "period_year"), "period_year")
                period_number = _int(_require_str(row.get("period_number"), "period_number"), "period_number")
                target_value  = _decimal(_require_str(row.get("target_value"), "target_value"), "target_value")
                minimum_value = _opt_decimal(row.get("minimum_value"), "minimum_value")
                stretch_value = _opt_decimal(row.get("stretch_value"), "stretch_value")

                user_id     = await _user_id_from_emp(_str(row.get("employee_id")), db, "employee_id")
                division_id = await _div_id(_str(row.get("division_code")), db)

                if not user_id and not division_id:
                    raise ValueError(
                        "Isi salah satu: employee_id (target individu) atau division_code (target divisi)"
                    )

                db.add(KPITarget(
                    indicator_id=indicator_id,
                    user_id=user_id, division_id=division_id,
                    period=period, period_year=period_year, period_number=period_number,
                    target_value=target_value,
                    minimum_value=minimum_value,
                    stretch_value=stretch_value,
                ))
            imported += 1
        except Exception as exc:
            errors.append(ImportRowError(row=row_num, message=str(exc)))

    return ImportResult(
        resource="kpi-targets",
        total_rows=imported + skipped + len(errors),
        imported=imported, skipped=skipped, errors=errors,
    )


async def import_rkap(file_bytes: bytes, db: AsyncSession) -> ImportResult:
    """2-sheet workbook: Sheet 1 = RKAP_HEADER, Sheet 2 = RKAP_ITEM."""
    wb = load_workbook(BytesIO(file_bytes), data_only=True)

    imported_h = imported_i = skipped = 0
    errors: list[ImportRowError] = []

    # ── Sheet 1: headers ─────────────────────────────────────────────────────
    ws1 = wb.worksheets[0]
    hdr1 = _read_headers(ws1)

    for row_num in range(DATA_START, ws1.max_row + 1):
        row = _row_to_dict(ws1, row_num, hdr1)
        if _is_empty(row):
            skipped += 1
            continue
        try:
            async with db.begin_nested():
                year        = _int(_require_str(row.get("year"), "year"), "year")
                title       = _require_str(row.get("title"), "title")
                desc        = _str(row.get("description"))
                tb_raw      = row.get("total_budget")
                total_budget = _decimal(tb_raw, "total_budget") if tb_raw not in (None, "") else Decimal("0")

                dup = await db.execute(select(RKAP).where(RKAP.year == year))
                if dup.scalar_one_or_none():
                    raise ValueError(f"RKAP tahun {year} sudah ada")

                db.add(RKAP(year=year, title=title, description=desc, total_budget=total_budget))
            imported_h += 1
        except Exception as exc:
            errors.append(ImportRowError(row=row_num, field="RKAP_HEADER", message=str(exc)))

    # ── Sheet 2: items ────────────────────────────────────────────────────────
    if len(wb.worksheets) > 1:
        ws2 = wb.worksheets[1]
        hdr2 = _read_headers(ws2)

        for row_num in range(DATA_START, ws2.max_row + 1):
            row = _row_to_dict(ws2, row_num, hdr2)
            if _is_empty(row):
                skipped += 1
                continue
            try:
                async with db.begin_nested():
                    rkap_year     = _int(_require_str(row.get("rkap_year"), "rkap_year"), "rkap_year")
                    rkap_id       = await _rkap_id(rkap_year, db)
                    division_id   = await _div_id(_require_str(row.get("division_code"), "division_code"), db)
                    activity_name = _require_str(row.get("activity_name"), "activity_name")
                    budget_planned  = _decimal(_require_str(row.get("budget_planned"), "budget_planned"), "budget_planned")
                    br_raw          = row.get("budget_realized")
                    budget_realized = _decimal(br_raw, "budget_realized") if br_raw not in (None, "") else Decimal("0")

                    db.add(RKAPItem(
                        rkap_id=rkap_id, division_id=division_id,
                        activity_name=activity_name,
                        budget_planned=budget_planned, budget_realized=budget_realized,
                        q1_target=_opt_decimal(row.get("q1_target"), "q1_target"),
                        q2_target=_opt_decimal(row.get("q2_target"), "q2_target"),
                        q3_target=_opt_decimal(row.get("q3_target"), "q3_target"),
                        q4_target=_opt_decimal(row.get("q4_target"), "q4_target"),
                        notes=_str(row.get("notes")),
                    ))
                imported_i += 1
            except Exception as exc:
                errors.append(ImportRowError(row=row_num, field="RKAP_ITEM", message=str(exc)))

    total_imported = imported_h + imported_i
    return ImportResult(
        resource="rkap",
        total_rows=total_imported + skipped + len(errors),
        imported=total_imported, skipped=skipped, errors=errors,
    )


async def import_work_cards(file_bytes: bytes, db: AsyncSession, created_by_id) -> ImportResult:
    wb = load_workbook(BytesIO(file_bytes), data_only=True)
    ws = wb.active
    headers = _read_headers(ws)

    imported = skipped = 0
    errors: list[ImportRowError] = []

    for row_num in range(DATA_START, ws.max_row + 1):
        row = _row_to_dict(ws, row_num, headers)
        if _is_empty(row):
            skipped += 1
            continue
        try:
            async with db.begin_nested():
                title       = _require_str(row.get("title"), "title")
                description = _str(row.get("description"))

                priority_raw = _str(row.get("priority")) or "medium"
                try:
                    priority = WorkCardPriority(priority_raw)
                except ValueError:
                    raise ValueError(f"Prioritas '{priority_raw}' tidak valid. Pilih: critical, high, medium, low")

                pt_raw = _str(row.get("project_type"))
                project_type = None
                if pt_raw:
                    try:
                        project_type = ProjectType(pt_raw)
                    except ValueError:
                        raise ValueError(f"project_type '{pt_raw}' tidak valid. Pilih: psn, pmn, team_leader")

                planned_start = _parse_dt(row.get("planned_start"), "planned_start")
                planned_end   = _parse_dt(row.get("planned_end"), "planned_end")
                if planned_end <= planned_start:
                    raise ValueError("planned_end harus setelah planned_start")

                kpi_ind_id  = await _kpi_id(_str(row.get("kpi_indicator_code")), db, "kpi_indicator_code")
                kcw         = _opt_decimal(row.get("kpi_contribution_weight"), "kpi_contribution_weight")
                assignee_id = await _user_id_from_emp(_str(row.get("assignee_employee_id")), db, "assignee_employee_id")
                out_desc    = _str(row.get("output_description"))

                db.add(WorkCard(
                    card_number=_gen_card_number(),
                    title=title, description=description,
                    priority=priority, project_type=project_type,
                    planned_start=planned_start, planned_end=planned_end,
                    kpi_indicator_id=kpi_ind_id,
                    kpi_contribution_weight=kcw,
                    assignee_id=assignee_id,
                    created_by_id=created_by_id,
                    output_description=out_desc,
                    status=WorkCardStatus.DRAFT,
                    sla_status=SLAStatus.ON_TRACK,
                    approval_status=ApprovalStatus.PENDING,
                    progress_pct=0,
                ))
            imported += 1
        except Exception as exc:
            errors.append(ImportRowError(row=row_num, message=str(exc)))

    return ImportResult(
        resource="work-cards",
        total_rows=imported + skipped + len(errors),
        imported=imported, skipped=skipped, errors=errors,
    )


# ── Dispatcher ────────────────────────────────────────────────────────────────

VALID_RESOURCES = frozenset({
    "divisions", "positions", "users",
    "kpi-indicators", "kpi-targets",
    "rkap", "work-cards",
})


async def run_import(
    resource: str,
    file_bytes: bytes,
    db: AsyncSession,
    current_user_id=None,
) -> ImportResult:
    if resource == "divisions":
        result = await import_divisions(file_bytes, db)
    elif resource == "positions":
        result = await import_positions(file_bytes, db)
    elif resource == "users":
        result = await import_users(file_bytes, db)
    elif resource == "kpi-indicators":
        result = await import_kpi_indicators(file_bytes, db)
    elif resource == "kpi-targets":
        result = await import_kpi_targets(file_bytes, db)
    elif resource == "rkap":
        result = await import_rkap(file_bytes, db)
    elif resource == "work-cards":
        result = await import_work_cards(file_bytes, db, current_user_id)
    else:
        raise ValueError(f"Resource tidak dikenali: {resource!r}")

    return result
