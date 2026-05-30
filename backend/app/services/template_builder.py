"""
template_builder.py
Generates upload-ready Excel templates on-the-fly for PMP Horizon bulk import.

Row layout (1-indexed):
  Row 1  : Title bar            (merged, navy bg)
  Row 2  : Legend bar           (merged, blue bg)
  Row 3  : Column headers       (exact API field names; yellow=required, gray=optional)
  Row 4  : Deskripsi kolom      (italic, gray text)
  Row 5  : Contoh nilai         (light-green bg)
  Row 6+ : Baris data kosong

Import service reads headers from row 3, data from row 6+.
"""

from dataclasses import dataclass, field
from io import BytesIO

from openpyxl import Workbook
from openpyxl.styles import Alignment, Border, Font, PatternFill, Side
from openpyxl.utils import get_column_letter
from openpyxl.worksheet.datavalidation import DataValidation

# ── Colour palette ────────────────────────────────────────────────────────────
_NAVY   = "1B3054"
_BLUE   = "2E6EBC"
_TEAL   = "00838F"
_YLBG   = "FFF9C4"   # required header background
_YLTEXT = "E65100"   # required header text
_GRAY   = "EEEEEE"   # optional header background
_GTXT   = "546E7A"   # optional header text
_LGBG   = "E8F5E9"   # example row background
_LGTXT  = "1B5E20"   # example row text
_WHITE  = "FFFFFF"
_DARK   = "1A1A1A"
_ITGRAY = "757575"   # description row text

HEADER_ROW   = 3
DESC_ROW     = 4
EXAMPLE_ROW  = 5
DATA_START   = 6
DATA_ROWS    = 40    # empty rows pre-formatted


@dataclass
class ColDef:
    name: str               # exact API field name used as header
    label: str              # Indonesian label (shown in desc row)
    required: bool
    dtype: str              # text | integer | decimal | email | enum | datetime | bool
    description: str        # Indonesian description shown in desc row
    example: str            # example value (string)
    enum_values: list[str] = field(default_factory=list)
    width: float = 22.0


# ── Low-level style helpers ───────────────────────────────────────────────────

def _fill(hex_color: str) -> PatternFill:
    return PatternFill("solid", fgColor=hex_color)


def _font(hex_color: str = _DARK, bold: bool = False, italic: bool = False,
          size: int = 10, name: str = "Arial") -> Font:
    return Font(name=name, size=size, color=hex_color, bold=bold, italic=italic)


def _border_thin() -> Border:
    thin = Side(style="thin", color="CCCCCC")
    return Border(left=thin, right=thin, top=thin, bottom=thin)


def _align(h: str = "left", v: str = "center", wrap: bool = False) -> Alignment:
    return Alignment(horizontal=h, vertical=v, wrap_text=wrap)


# ── Sheet builder ─────────────────────────────────────────────────────────────

def _build_sheet(ws, title: str, subtitle: str, cols: list[ColDef]) -> None:
    ncols = len(cols)

    # ── Row 1: Title ──────────────────────────────────────────────────────────
    ws.merge_cells(f"A1:{get_column_letter(ncols)}1")
    c = ws.cell(row=1, column=1, value=title)
    c.fill = _fill(_NAVY)
    c.font = _font(_WHITE, bold=True, size=12)
    c.alignment = _align("center", "center")
    ws.row_dimensions[1].height = 28

    # ── Row 2: Legend / subtitle ──────────────────────────────────────────────
    ws.merge_cells(f"A2:{get_column_letter(ncols)}2")
    c = ws.cell(row=2, column=1, value=subtitle)
    c.fill = _fill(_BLUE)
    c.font = _font(_WHITE, size=9)
    c.alignment = _align("center", "center")
    ws.row_dimensions[2].height = 18

    # ── Row 3: Headers ────────────────────────────────────────────────────────
    ws.row_dimensions[HEADER_ROW].height = 30
    for ci, col in enumerate(cols, start=1):
        req_marker = " *" if col.required else ""
        c = ws.cell(row=HEADER_ROW, column=ci, value=f"{col.name}{req_marker}")
        c.fill   = _fill(_YLBG if col.required else _GRAY)
        c.font   = _font(_YLTEXT if col.required else _GTXT, bold=True, size=9)
        c.border = _border_thin()
        c.alignment = _align("center", "center")
        ws.column_dimensions[get_column_letter(ci)].width = col.width

    # ── Row 4: Descriptions ───────────────────────────────────────────────────
    ws.row_dimensions[DESC_ROW].height = 40
    for ci, col in enumerate(cols, start=1):
        req_label  = "WAJIB" if col.required else "OPSIONAL"
        type_label = col.dtype.upper()
        if col.enum_values:
            type_label += f": {' | '.join(col.enum_values)}"
        text = f"[{req_label}] {col.description}\nTipe: {type_label}"
        c = ws.cell(row=DESC_ROW, column=ci, value=text)
        c.font      = _font(_ITGRAY, italic=True, size=8)
        c.border    = _border_thin()
        c.alignment = _align("left", "top", wrap=True)
        c.fill      = _fill("FAFAFA")

    # ── Row 5: Example ────────────────────────────────────────────────────────
    ws.row_dimensions[EXAMPLE_ROW].height = 18
    # Label in first column merged
    ws.merge_cells(f"A{EXAMPLE_ROW}:{get_column_letter(ncols)}{EXAMPLE_ROW}")
    lbl_cell = ws.cell(row=EXAMPLE_ROW, column=1)
    lbl_cell.value     = None
    lbl_cell.fill      = _fill(_LGBG)

    # Unmerge just to write per-cell — overwrite merged with per-cell writes
    # openpyxl: merge then write individual cells works if we write before merge
    # Re-do: don't merge row 5; write example per column
    # (merged cells already set above, need to unmerge)
    try:
        ws.unmerge_cells(f"A{EXAMPLE_ROW}:{get_column_letter(ncols)}{EXAMPLE_ROW}")
    except Exception:
        pass

    for ci, col in enumerate(cols, start=1):
        c = ws.cell(row=EXAMPLE_ROW, column=ci, value=col.example)
        c.fill      = _fill(_LGBG)
        c.font      = _font(_LGTXT, italic=True, size=9)
        c.border    = _border_thin()
        c.alignment = _align("left", "center")

    # ── Rows 6+: Data rows ────────────────────────────────────────────────────
    for row in range(DATA_START, DATA_START + DATA_ROWS):
        ws.row_dimensions[row].height = 17
        alt = row % 2 == 0
        row_fill = _fill("EFF3FB") if alt else _fill(_WHITE)
        for ci in range(1, ncols + 1):
            c = ws.cell(row=row, column=ci, value=None)
            c.fill      = row_fill
            c.border    = _border_thin()
            c.alignment = _align("left", "center")

    # ── Data validation for enum columns ─────────────────────────────────────
    for ci, col in enumerate(cols, start=1):
        if col.dtype == "enum" and col.enum_values:
            dv = DataValidation(
                type="list",
                formula1=f'"{",".join(col.enum_values)}"',
                allow_blank=not col.required,
                showErrorMessage=True,
                errorTitle="Nilai tidak valid",
                error=f"Pilih salah satu: {', '.join(col.enum_values)}",
                showDropDown=False,
            )
            col_letter = get_column_letter(ci)
            dv.sqref = f"{col_letter}{DATA_START}:{col_letter}{DATA_START + DATA_ROWS - 1}"
            ws.add_data_validation(dv)

    # Freeze panes at first data row
    ws.freeze_panes = f"A{DATA_START}"


# ── Column definitions per resource ──────────────────────────────────────────

def _cols_divisions() -> list[ColDef]:
    return [
        ColDef("name",        "Nama Divisi",     True,  "text",    "Nama lengkap divisi (unik)",                           "Divisi Produksi Senjata",    width=30),
        ColDef("code",        "Kode Divisi",      True,  "text",    "Kode unik divisi, maks 20 karakter",                   "PROD-SENJATA",               width=18),
        ColDef("description", "Deskripsi",        False, "text",    "Deskripsi fungsi / tanggung jawab divisi",              "Mengelola produksi senjata", width=35),
        ColDef("parent_code", "Kode Divisi Induk",False, "text",    "Kode divisi induk. Kosongkan jika divisi root",        "PROD",                       width=22),
    ]


def _cols_positions() -> list[ColDef]:
    return [
        ColDef("title",         "Nama Jabatan",    True,  "text",    "Nama lengkap jabatan, maks 150 karakter",             "Kepala Sub Divisi Produksi", width=32),
        ColDef("code",          "Kode Jabatan",    True,  "text",    "Kode unik jabatan, maks 30 karakter",                  "KSD-PROD-001",              width=20),
        ColDef("level",         "Level",           False, "integer", "Level jabatan 1–10 (1=staf, 10=direksi). Default: 1",  "3",                         width=12),
        ColDef("division_code", "Kode Divisi",     True,  "text",    "Kode divisi yang memiliki jabatan ini (harus ada)",    "PROD-SENJATA",              width=22),
    ]


def _cols_users() -> list[ColDef]:
    return [
        ColDef("employee_id",          "ID Karyawan",     True,  "text",    "ID karyawan unik, maks 20 karakter",                       "EMP-2026-001",              width=18),
        ColDef("full_name",            "Nama Lengkap",    True,  "text",    "Nama lengkap karyawan, maks 200 karakter",                  "Budi Santoso",             width=28),
        ColDef("email",                "Email",           True,  "email",   "Alamat email login (unik)",                                 "budi.santoso@pindad.co.id", width=30),
        ColDef("password",             "Password Awal",   True,  "text",    "Password awal min 8 karakter (karyawan diminta ubah)",       "Pindad@2026",              width=18),
        ColDef("role",                 "Role",            False, "enum",    "Role sistem. Default: employee",                            "employee",
               enum_values=["super_admin","admin","manager","employee","viewer"],            width=16),
        ColDef("phone",                "No. Telepon",     False, "text",    "Nomor telepon karyawan",                                    "08123456789",              width=18),
        ColDef("division_code",        "Kode Divisi",     False, "text",    "Kode divisi tempat karyawan bertugas",                      "PROD-SENJATA",             width=22),
        ColDef("position_code",        "Kode Jabatan",    False, "text",    "Kode jabatan karyawan",                                     "KSD-PROD-001",             width=22),
        ColDef("manager_employee_id",  "ID Atasan",       False, "text",    "Employee ID atasan langsung. Kosongkan jika tidak ada",      "EMP-2026-BOD-002",         width=22),
    ]


def _cols_kpi_indicators() -> list[ColDef]:
    return [
        ColDef("code",               "Kode KPI",          True,  "text",    "Kode unik indikator KPI, maks 30 karakter",           "KPI-FIN-001",             width=18),
        ColDef("name",               "Nama Indikator",    True,  "text",    "Nama lengkap indikator KPI, maks 200 karakter",        "Tingkat Penyerapan RKAP", width=35),
        ColDef("description",        "Deskripsi",         False, "text",    "Penjelasan detail indikator",                          "Mengukur realisasi RKAP", width=35),
        ColDef("category",           "Kategori BSC",      True,  "enum",    "Perspektif Balanced Scorecard",                        "financial",
               enum_values=["financial","customer","internal_process","learning_growth"],   width=22),
        ColDef("kpi_type",           "Tipe KPI",          False, "enum",    "Cara pengukuran. Default: quantitative",               "quantitative",
               enum_values=["quantitative","qualitative"],                                  width=18),
        ColDef("unit",               "Satuan",            False, "text",    "Satuan pengukuran (%, Rp, unit, dsb.)",               "%",                       width=12),
        ColDef("weight",             "Bobot",             False, "decimal", "Bobot indikator (angka desimal ≥0). Default: 1.0",    "1.0",                     width=12),
        ColDef("owner_division_code","Kode Divisi Pemilik",False,"text",    "Kode divisi yang bertanggung jawab",                  "KEUANGAN",                width=24),
    ]


def _cols_kpi_targets() -> list[ColDef]:
    return [
        ColDef("indicator_code", "Kode Indikator",  True,  "text",    "Kode indikator KPI yang menjadi target",               "KPI-FIN-001",  width=20),
        ColDef("period",         "Periode",         True,  "enum",    "Jenis periode pengukuran",                             "quarterly",
               enum_values=["monthly","quarterly","semester","annual"],                     width=16),
        ColDef("period_year",    "Tahun",           True,  "integer", "Tahun target, antara 2020–2100",                       "2026",          width=10),
        ColDef("period_number",  "Nomor Periode",   True,  "integer", "Nomor periode: Monthly=1–12, Quarterly=1–4, dsb.",     "1",             width=16),
        ColDef("target_value",   "Nilai Target",    True,  "decimal", "Nilai target yang harus dicapai",                      "95.0",          width=16),
        ColDef("minimum_value",  "Nilai Minimum",   False, "decimal", "Nilai minimum (threshold terendah)",                   "80.0",          width=16),
        ColDef("stretch_value",  "Nilai Stretch",   False, "decimal", "Nilai stretch / terbaik yang bisa dicapai",            "100.0",         width=16),
        ColDef("employee_id",    "Employee ID User",False, "text",    "Employee ID karyawan (target individu). Kosongkan jika target divisi","EMP-2026-001", width=22),
        ColDef("division_code",  "Kode Divisi",     False, "text",    "Kode divisi (target divisi). Kosongkan jika target individu",        "KEUANGAN",    width=22),
    ]


def _cols_rkap_header() -> list[ColDef]:
    return [
        ColDef("year",         "Tahun Anggaran", True,  "integer", "Tahun RKAP, antara 2020–2099",             "2026",                    width=16),
        ColDef("title",        "Judul RKAP",     True,  "text",    "Judul RKAP, maks 200 karakter",            "RKAP PT Pindad 2026",     width=35),
        ColDef("description",  "Deskripsi",      False, "text",    "Deskripsi tambahan RKAP",                  "Rencana kerja anggaran",  width=40),
        ColDef("total_budget", "Total Anggaran", False, "decimal", "Total anggaran dalam Rupiah (opsional)",   "5000000000",              width=20),
    ]


def _cols_rkap_items() -> list[ColDef]:
    return [
        ColDef("rkap_year",       "Tahun RKAP",        True,  "integer", "Tahun RKAP induk yang sudah dibuat",           "2026",                    width=14),
        ColDef("division_code",   "Kode Divisi",        True,  "text",    "Kode divisi pelaksana kegiatan",               "PROD-SENJATA",            width=22),
        ColDef("activity_name",   "Nama Kegiatan",      True,  "text",    "Nama kegiatan anggaran, maks 300 karakter",    "Pengadaan Mesin CNC",     width=40),
        ColDef("budget_planned",  "Anggaran Rencana",   True,  "decimal", "Anggaran yang direncanakan (Rp)",              "1000000000",              width=20),
        ColDef("budget_realized", "Anggaran Realisasi", False, "decimal", "Anggaran yang sudah terealisasi (Rp). Default: 0","0",                   width=22),
        ColDef("q1_target",       "Target Q1 (%)",      False, "decimal", "Persentase target di Q1 (0–100)",              "25.0",                    width=15),
        ColDef("q2_target",       "Target Q2 (%)",      False, "decimal", "Persentase target di Q2 (0–100)",              "50.0",                    width=15),
        ColDef("q3_target",       "Target Q3 (%)",      False, "decimal", "Persentase target di Q3 (0–100)",              "75.0",                    width=15),
        ColDef("q4_target",       "Target Q4 (%)",      False, "decimal", "Persentase target di Q4 (0–100)",              "100.0",                   width=15),
        ColDef("notes",           "Catatan",            False, "text",    "Catatan tambahan",                             "",                        width=30),
    ]


def _cols_work_cards() -> list[ColDef]:
    return [
        ColDef("title",                  "Judul",              True,  "text",     "Judul work card, maks 300 karakter",                        "Laporan Q1 Produksi",     width=35),
        ColDef("description",            "Deskripsi",          False, "text",     "Deskripsi detail pekerjaan",                                 "Buat laporan bulanan",    width=35),
        ColDef("priority",               "Prioritas",          False, "enum",     "Tingkat prioritas. Default: medium",                         "medium",
               enum_values=["critical","high","medium","low"],                                                                                   width=14),
        ColDef("project_type",           "Tipe Proyek",        False, "enum",     "Klasifikasi proyek khusus (kosongkan jika reguler)",         "",
               enum_values=["psn","pmn","team_leader"],                                                                                          width=16),
        ColDef("planned_start",          "Tanggal Mulai",      True,  "datetime", "Format: YYYY-MM-DD HH:MM (contoh: 2026-01-02 09:00)",        "2026-01-02 09:00",        width=20),
        ColDef("planned_end",            "Tanggal Selesai",    True,  "datetime", "Format: YYYY-MM-DD HH:MM. Harus setelah planned_start",      "2026-03-31 17:00",        width=20),
        ColDef("kpi_indicator_code",     "Kode Indikator KPI", False, "text",     "Kode KPI terkait (opsional)",                                "KPI-FIN-001",             width=22),
        ColDef("kpi_contribution_weight","Bobot Kontribusi KPI",False,"decimal",  "Persen kontribusi ke KPI (0–100). Isi jika ada kpi_indicator","10.0",                   width=24),
        ColDef("assignee_employee_id",   "Employee ID Pelaksana",False,"text",    "Employee ID karyawan yang mengerjakan",                      "EMP-2026-001",            width=24),
        ColDef("output_description",     "Deskripsi Output",   False, "text",     "Deskripsi output/deliverable yang dihasilkan",               "Laporan Q1 format PDF",   width=30),
    ]


# ── Public API ────────────────────────────────────────────────────────────────

RESOURCE_LABELS: dict[str, str] = {
    "divisions":      "Divisi (Satuan Organisasi)",
    "positions":      "Jabatan",
    "users":          "Karyawan / Pengguna",
    "kpi-indicators": "Indikator KPI",
    "kpi-targets":    "Target KPI",
    "rkap":           "RKAP (Header + Item Kegiatan)",
    "work-cards":     "Work Card (Kartu Kerja)",
}

RESOURCE_FILENAMES: dict[str, str] = {
    "divisions":      "TEMPLATE_UPLOAD_DIVISI.xlsx",
    "positions":      "TEMPLATE_UPLOAD_JABATAN.xlsx",
    "users":          "TEMPLATE_UPLOAD_KARYAWAN.xlsx",
    "kpi-indicators": "TEMPLATE_UPLOAD_KPI_INDIKATOR.xlsx",
    "kpi-targets":    "TEMPLATE_UPLOAD_KPI_TARGET.xlsx",
    "rkap":           "TEMPLATE_UPLOAD_RKAP.xlsx",
    "work-cards":     "TEMPLATE_UPLOAD_WORK_CARD.xlsx",
}


def build_template_bytes(resource: str) -> bytes:
    """Return raw bytes of the Excel template for the given resource slug."""
    wb = Workbook()

    if resource == "divisions":
        ws = wb.active
        ws.title = "DIVISI"
        req_count = sum(1 for c in _cols_divisions() if c.required)
        _build_sheet(
            ws,
            title=f"TEMPLATE UPLOAD DIVISI — PMP Horizon",
            subtitle=(
                f"Kolom bertanda * = WAJIB ({req_count} kolom)  |  "
                "Import: POST /api/v1/import/divisions  |  "
                "Data mulai baris 6"
            ),
            cols=_cols_divisions(),
        )

    elif resource == "positions":
        ws = wb.active
        ws.title = "JABATAN"
        req_count = sum(1 for c in _cols_positions() if c.required)
        _build_sheet(
            ws,
            title="TEMPLATE UPLOAD JABATAN — PMP Horizon",
            subtitle=(
                f"Kolom bertanda * = WAJIB ({req_count} kolom)  |  "
                "Import setelah DIVISI selesai di-upload  |  "
                "Data mulai baris 6"
            ),
            cols=_cols_positions(),
        )

    elif resource == "users":
        ws = wb.active
        ws.title = "KARYAWAN"
        req_count = sum(1 for c in _cols_users() if c.required)
        _build_sheet(
            ws,
            title="TEMPLATE UPLOAD KARYAWAN — PMP Horizon",
            subtitle=(
                f"Kolom bertanda * = WAJIB ({req_count} kolom)  |  "
                "Import setelah DIVISI & JABATAN selesai  |  "
                "Data mulai baris 6"
            ),
            cols=_cols_users(),
        )

    elif resource == "kpi-indicators":
        ws = wb.active
        ws.title = "KPI_INDIKATOR"
        req_count = sum(1 for c in _cols_kpi_indicators() if c.required)
        _build_sheet(
            ws,
            title="TEMPLATE UPLOAD KPI INDIKATOR — PMP Horizon",
            subtitle=(
                f"Kolom bertanda * = WAJIB ({req_count} kolom)  |  "
                "Import: POST /api/v1/import/kpi-indicators  |  "
                "Data mulai baris 6"
            ),
            cols=_cols_kpi_indicators(),
        )

    elif resource == "kpi-targets":
        ws = wb.active
        ws.title = "KPI_TARGET"
        req_count = sum(1 for c in _cols_kpi_targets() if c.required)
        _build_sheet(
            ws,
            title="TEMPLATE UPLOAD KPI TARGET — PMP Horizon",
            subtitle=(
                f"Kolom bertanda * = WAJIB ({req_count} kolom)  |  "
                "Import setelah KPI INDIKATOR & KARYAWAN selesai  |  "
                "Data mulai baris 6"
            ),
            cols=_cols_kpi_targets(),
        )

    elif resource == "rkap":
        # Sheet 1: RKAP Header
        ws1 = wb.active
        ws1.title = "RKAP_HEADER"
        req_h = sum(1 for c in _cols_rkap_header() if c.required)
        _build_sheet(
            ws1,
            title="TEMPLATE UPLOAD RKAP — Sheet 1: Header RKAP",
            subtitle=(
                f"Kolom bertanda * = WAJIB ({req_h} kolom)  |  "
                "Import SHEET INI dulu, lalu RKAP_ITEM  |  "
                "Data mulai baris 6"
            ),
            cols=_cols_rkap_header(),
        )
        # Sheet 2: RKAP Items
        ws2 = wb.create_sheet("RKAP_ITEM")
        req_i = sum(1 for c in _cols_rkap_items() if c.required)
        _build_sheet(
            ws2,
            title="TEMPLATE UPLOAD RKAP — Sheet 2: Item Kegiatan",
            subtitle=(
                f"Kolom bertanda * = WAJIB ({req_i} kolom)  |  "
                "rkap_year harus merujuk tahun RKAP yang sudah dibuat  |  "
                "Data mulai baris 6"
            ),
            cols=_cols_rkap_items(),
        )

    elif resource == "work-cards":
        ws = wb.active
        ws.title = "WORK_CARD"
        req_count = sum(1 for c in _cols_work_cards() if c.required)
        _build_sheet(
            ws,
            title="TEMPLATE UPLOAD WORK CARD — PMP Horizon",
            subtitle=(
                f"Kolom bertanda * = WAJIB ({req_count} kolom)  |  "
                "Import setelah KARYAWAN & KPI INDIKATOR selesai  |  "
                "Data mulai baris 6"
            ),
            cols=_cols_work_cards(),
        )

    else:
        raise ValueError(f"Resource tidak dikenali: {resource!r}")

    buf = BytesIO()
    wb.save(buf)
    buf.seek(0)
    return buf.getvalue()
