"""
Seed data — Struktur Organisasi PT Pindad (Persero)

Hierarki:
  Direksi (BOD)
    └─ Divisi Produksi  (dikepalai General Manager)
    │    └─ Departemen  (dikepalai Manager)
    │         └─ Sub Departemen  (dikepalai Junior Manager)
    │               └─ Staf Strata 4
    │               └─ Staf Strata 5
    └─ Divisi Support   (dikepalai Vice President)
         └─ ... (idem)

Position Level:
  10 = Direktur Utama
   9 = Direktur
   8 = General Manager / Vice President
   6 = Manager
   4 = Junior Manager
   2 = Staf Strata 4
   1 = Staf Strata 5

System Role → UserRole:
  Direktur Utama  → SUPER_ADMIN
  Direktur        → ADMIN
  GM / VP         → MANAGER
  Manager / JM    → MANAGER
  Staf            → EMPLOYEE

Jalankan:
  docker compose exec backend python infra/scripts/seed.py
  atau: make seed

  # Hanya work card (untuk re-seed parsial):
  docker compose exec backend python infra/scripts/seed.py --work-cards-only
"""
import argparse
import asyncio
import sys
import os
from datetime import date, timedelta

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "../.."))

from sqlalchemy import select

from app.core.security import hash_password
from app.db.session import AsyncSessionLocal
from app.models.enums import (
    UserRole, KPICategory, KPIType,
    WorkCardStatus, WorkCardPriority, ProjectType,
)
from app.models.user import Division, Position, User
from app.models.kpi import KPIIndicator
from app.models.work_card import WorkCard

# ── Password default semua user seed ──────────────────────────────────────────
DEFAULT_PASSWORD = "Pindad@2026"

# ── Employee ID counter ────────────────────────────────────────────────────────
_emp_seq = 0


def _emp_id() -> str:
    global _emp_seq
    _emp_seq += 1
    return f"PND-{_emp_seq:05d}"


# ══════════════════════════════════════════════════════════════════════════════
# DEFINISI STRUKTUR ORGANISASI
# ══════════════════════════════════════════════════════════════════════════════

# Setiap divisi produksi mempunyai key:
#   div   → data Division
#   gm    → data General Manager (name + email)
#   depts → list departemen, tiap departemen punya:
#               div  → data Division (departemen)
#               mgr  → data Manager
#               sdepts → list sub-departemen, tiap sub-dept punya:
#                           div   → data Division (sub-dept)
#                           jmgr  → data Junior Manager
#                           staff → [{"name": ..., "email": ..., "strata": 4|5}, ...]

PROD_DIVISIONS = [
    {
        "div": {
            "name": "Divisi Senjata",
            "code": "DIV-SJT",
            "desc": "Produksi senjata ringan, senjata berat, dan sistem persenjataan",
        },
        "gm": {"name": "Ir. Hendra Prasetya, M.T.", "email": "gm.senjata@pindad.co.id"},
        "depts": [
            {
                "div": {
                    "name": "Departemen Produksi Senjata",
                    "code": "DEPT-SJT-PRD",
                    "desc": "Produksi dan perakitan senjata",
                },
                "mgr": {"name": "Agus Riyanto, S.T.", "email": "mgr.sjt.prd@pindad.co.id"},
                "sdepts": [
                    {
                        "div": {"name": "Sub Dept. Machining Senjata", "code": "SDEPT-SJT-MCH"},
                        "jmgr": {"name": "Bambang Wijaya", "email": "jmgr.sjt.mch@pindad.co.id"},
                        "staff": [
                            {"name": "Eko Saputro", "email": "s4.sjt.mch@pindad.co.id", "strata": 4},
                            {"name": "Fitri Handayani", "email": "s5.sjt.mch@pindad.co.id", "strata": 5},
                        ],
                    },
                    {
                        "div": {"name": "Sub Dept. Assembly Senjata", "code": "SDEPT-SJT-ASM"},
                        "jmgr": {"name": "Cahya Nugraha", "email": "jmgr.sjt.asm@pindad.co.id"},
                        "staff": [
                            {"name": "Dian Pertiwi", "email": "s4.sjt.asm@pindad.co.id", "strata": 4},
                            {"name": "Endang Sari", "email": "s5.sjt.asm@pindad.co.id", "strata": 5},
                        ],
                    },
                ],
            },
            {
                "div": {
                    "name": "Departemen QC Senjata",
                    "code": "DEPT-SJT-QC",
                    "desc": "Quality control dan pengujian senjata",
                },
                "mgr": {"name": "Fajar Kurniawan, S.T.", "email": "mgr.sjt.qc@pindad.co.id"},
                "sdepts": [
                    {
                        "div": {"name": "Sub Dept. Inspeksi Senjata", "code": "SDEPT-SJT-INSP"},
                        "jmgr": {"name": "Gunawan Setiadi", "email": "jmgr.sjt.insp@pindad.co.id"},
                        "staff": [
                            {"name": "Heni Kurniasih", "email": "s4.sjt.insp@pindad.co.id", "strata": 4},
                            {"name": "Imam Santoso", "email": "s5.sjt.insp@pindad.co.id", "strata": 5},
                        ],
                    },
                    {
                        "div": {"name": "Sub Dept. Testing & Validasi Senjata", "code": "SDEPT-SJT-TST"},
                        "jmgr": {"name": "Joko Prabowo", "email": "jmgr.sjt.tst@pindad.co.id"},
                        "staff": [
                            {"name": "Kartini Dewi", "email": "s4.sjt.tst@pindad.co.id", "strata": 4},
                            {"name": "Lukman Hakim", "email": "s5.sjt.tst@pindad.co.id", "strata": 5},
                        ],
                    },
                ],
            },
        ],
    },
    {
        "div": {
            "name": "Divisi Amunisi",
            "code": "DIV-AMN",
            "desc": "Produksi amunisi kaliber kecil dan besar untuk kebutuhan TNI/Polri",
        },
        "gm": {"name": "Drs. Mulyadi Santoso, M.T.", "email": "gm.amunisi@pindad.co.id"},
        "depts": [
            {
                "div": {
                    "name": "Departemen Produksi Amunisi",
                    "code": "DEPT-AMN-PRD",
                    "desc": "Produksi amunisi dan komponen",
                },
                "mgr": {"name": "Nanda Pratiwi, S.T.", "email": "mgr.amn.prd@pindad.co.id"},
                "sdepts": [
                    {
                        "div": {"name": "Sub Dept. Propellant & Isian", "code": "SDEPT-AMN-PRP"},
                        "jmgr": {"name": "Oki Firmansyah", "email": "jmgr.amn.prp@pindad.co.id"},
                        "staff": [
                            {"name": "Prima Cahyana", "email": "s4.amn.prp@pindad.co.id", "strata": 4},
                            {"name": "Qori Wulandari", "email": "s5.amn.prp@pindad.co.id", "strata": 5},
                        ],
                    },
                    {
                        "div": {"name": "Sub Dept. Fuze & Primer Amunisi", "code": "SDEPT-AMN-FZ"},
                        "jmgr": {"name": "Reza Aditama", "email": "jmgr.amn.fz@pindad.co.id"},
                        "staff": [
                            {"name": "Sari Wahyuni", "email": "s4.amn.fz@pindad.co.id", "strata": 4},
                            {"name": "Taufik Hidayat", "email": "s5.amn.fz@pindad.co.id", "strata": 5},
                        ],
                    },
                ],
            },
            {
                "div": {
                    "name": "Departemen QC Amunisi",
                    "code": "DEPT-AMN-QC",
                    "desc": "Pengujian kualitas dan ballistik amunisi",
                },
                "mgr": {"name": "Umar Fauzi, S.T.", "email": "mgr.amn.qc@pindad.co.id"},
                "sdepts": [
                    {
                        "div": {"name": "Sub Dept. Inspeksi Amunisi", "code": "SDEPT-AMN-INSP"},
                        "jmgr": {"name": "Vera Kusumawati", "email": "jmgr.amn.insp@pindad.co.id"},
                        "staff": [
                            {"name": "Wahyu Setiawan", "email": "s4.amn.insp@pindad.co.id", "strata": 4},
                            {"name": "Xenia Rosalinda", "email": "s5.amn.insp@pindad.co.id", "strata": 5},
                        ],
                    },
                    {
                        "div": {"name": "Sub Dept. Ballistics Test Amunisi", "code": "SDEPT-AMN-BT"},
                        "jmgr": {"name": "Yoga Pamungkas", "email": "jmgr.amn.bt@pindad.co.id"},
                        "staff": [
                            {"name": "Zahra Amelia", "email": "s4.amn.bt@pindad.co.id", "strata": 4},
                            {"name": "Andi Susanto", "email": "s5.amn.bt@pindad.co.id", "strata": 5},
                        ],
                    },
                ],
            },
        ],
    },
    {
        "div": {
            "name": "Divisi Kendaraan Khusus",
            "code": "DIV-KDR",
            "desc": "Produksi kendaraan tempur dan alutsista darat",
        },
        "gm": {"name": "Ir. Bambang Nugroho, M.Sc.", "email": "gm.kendaraan@pindad.co.id"},
        "depts": [
            {
                "div": {
                    "name": "Departemen Produksi Kendaraan",
                    "code": "DEPT-KDR-PRD",
                    "desc": "Fabrikasi dan perakitan kendaraan tempur",
                },
                "mgr": {"name": "Citra Ayu Lestari, S.T.", "email": "mgr.kdr.prd@pindad.co.id"},
                "sdepts": [
                    {
                        "div": {"name": "Sub Dept. Chassis & Struktur", "code": "SDEPT-KDR-CHS"},
                        "jmgr": {"name": "Dedy Hermawan", "email": "jmgr.kdr.chs@pindad.co.id"},
                        "staff": [
                            {"name": "Erni Rahayu", "email": "s4.kdr.chs@pindad.co.id", "strata": 4},
                            {"name": "Fandi Yulianto", "email": "s5.kdr.chs@pindad.co.id", "strata": 5},
                        ],
                    },
                    {
                        "div": {"name": "Sub Dept. Assembly Kendaraan", "code": "SDEPT-KDR-ASM"},
                        "jmgr": {"name": "Galih Prasetyo", "email": "jmgr.kdr.asm@pindad.co.id"},
                        "staff": [
                            {"name": "Hanifah Putri", "email": "s4.kdr.asm@pindad.co.id", "strata": 4},
                            {"name": "Irfan Maulana", "email": "s5.kdr.asm@pindad.co.id", "strata": 5},
                        ],
                    },
                ],
            },
            {
                "div": {
                    "name": "Departemen After Sales & Maintenance",
                    "code": "DEPT-KDR-AS",
                    "desc": "Layanan purna jual dan pemeliharaan kendaraan",
                },
                "mgr": {"name": "Juliana Sari, S.T.", "email": "mgr.kdr.as@pindad.co.id"},
                "sdepts": [
                    {
                        "div": {"name": "Sub Dept. Maintenance Kendaraan", "code": "SDEPT-KDR-MTC"},
                        "jmgr": {"name": "Kukuh Wibowo", "email": "jmgr.kdr.mtc@pindad.co.id"},
                        "staff": [
                            {"name": "Lestari Ningsih", "email": "s4.kdr.mtc@pindad.co.id", "strata": 4},
                            {"name": "Muhamad Yusuf", "email": "s5.kdr.mtc@pindad.co.id", "strata": 5},
                        ],
                    },
                    {
                        "div": {"name": "Sub Dept. Spare Parts Kendaraan", "code": "SDEPT-KDR-SP"},
                        "jmgr": {"name": "Nining Ratnasari", "email": "jmgr.kdr.sp@pindad.co.id"},
                        "staff": [
                            {"name": "Oto Kurnia", "email": "s4.kdr.sp@pindad.co.id", "strata": 4},
                            {"name": "Puji Astuti", "email": "s5.kdr.sp@pindad.co.id", "strata": 5},
                        ],
                    },
                ],
            },
        ],
    },
    {
        "div": {
            "name": "Divisi Mesin Industri",
            "code": "DIV-MSN",
            "desc": "Produksi mesin industri dan peralatan teknik presisi",
        },
        "gm": {"name": "Ir. Rahmat Hidayat, M.Eng.", "email": "gm.mesin@pindad.co.id"},
        "depts": [
            {
                "div": {
                    "name": "Departemen Engineering & Desain Mesin",
                    "code": "DEPT-MSN-ENG",
                    "desc": "Rekayasa dan perancangan produk mesin",
                },
                "mgr": {"name": "Setiawan Prabu, S.T., M.T.", "email": "mgr.msn.eng@pindad.co.id"},
                "sdepts": [
                    {
                        "div": {"name": "Sub Dept. Desain Produk Mesin", "code": "SDEPT-MSN-DSN"},
                        "jmgr": {"name": "Tari Anggraeni", "email": "jmgr.msn.dsn@pindad.co.id"},
                        "staff": [
                            {"name": "Ujang Santana", "email": "s4.msn.dsn@pindad.co.id", "strata": 4},
                            {"name": "Vina Maharani", "email": "s5.msn.dsn@pindad.co.id", "strata": 5},
                        ],
                    },
                    {
                        "div": {"name": "Sub Dept. Prototyping Mesin", "code": "SDEPT-MSN-PRT"},
                        "jmgr": {"name": "Wahid Fauzan", "email": "jmgr.msn.prt@pindad.co.id"},
                        "staff": [
                            {"name": "Yuni Puspita", "email": "s4.msn.prt@pindad.co.id", "strata": 4},
                            {"name": "Zulkifli Ahmad", "email": "s5.msn.prt@pindad.co.id", "strata": 5},
                        ],
                    },
                ],
            },
            {
                "div": {
                    "name": "Departemen Produksi Mesin",
                    "code": "DEPT-MSN-PRD",
                    "desc": "Fabrikasi dan perakitan mesin industri",
                },
                "mgr": {"name": "Aditya Rahman, S.T.", "email": "mgr.msn.prd@pindad.co.id"},
                "sdepts": [
                    {
                        "div": {"name": "Sub Dept. Fabrikasi Mesin", "code": "SDEPT-MSN-FBR"},
                        "jmgr": {"name": "Bela Purnama", "email": "jmgr.msn.fbr@pindad.co.id"},
                        "staff": [
                            {"name": "Candra Putra", "email": "s4.msn.fbr@pindad.co.id", "strata": 4},
                            {"name": "Dita Kusuma", "email": "s5.msn.fbr@pindad.co.id", "strata": 5},
                        ],
                    },
                    {
                        "div": {"name": "Sub Dept. Perakitan Mesin", "code": "SDEPT-MSN-PRK"},
                        "jmgr": {"name": "Eka Wijayanti", "email": "jmgr.msn.prk@pindad.co.id"},
                        "staff": [
                            {"name": "Febrianto Kuncoro", "email": "s4.msn.prk@pindad.co.id", "strata": 4},
                            {"name": "Gita Permata", "email": "s5.msn.prk@pindad.co.id", "strata": 5},
                        ],
                    },
                ],
            },
        ],
    },
]

SUPP_DIVISIONS = [
    {
        "div": {
            "name": "Divisi SDM & Umum",
            "code": "DIV-SDM",
            "desc": "Pengelolaan sumber daya manusia, umum, dan pengembangan organisasi",
        },
        "vp": {"name": "Dra. Hartini Kusumawardhani, M.M.", "email": "vp.sdm@pindad.co.id"},
        "depts": [
            {
                "div": {
                    "name": "Departemen Sumber Daya Manusia",
                    "code": "DEPT-SDM-HR",
                    "desc": "Rekrutmen, kompensasi, dan pengembangan SDM",
                },
                "mgr": {"name": "Indah Permatasari, M.Psi.", "email": "mgr.sdm.hr@pindad.co.id"},
                "sdepts": [
                    {
                        "div": {"name": "Sub Dept. Rekrutmen & Seleksi", "code": "SDEPT-SDM-RKT"},
                        "jmgr": {"name": "Jaya Kusuma", "email": "jmgr.sdm.rkt@pindad.co.id"},
                        "staff": [
                            {"name": "Kirana Sari", "email": "s4.sdm.rkt@pindad.co.id", "strata": 4},
                            {"name": "Laksmi Dewi", "email": "s5.sdm.rkt@pindad.co.id", "strata": 5},
                        ],
                    },
                    {
                        "div": {"name": "Sub Dept. Pengembangan Kompetensi", "code": "SDEPT-SDM-PKM"},
                        "jmgr": {"name": "Mardi Utomo", "email": "jmgr.sdm.pkm@pindad.co.id"},
                        "staff": [
                            {"name": "Nisa Rahmawati", "email": "s4.sdm.pkm@pindad.co.id", "strata": 4},
                            {"name": "Okta Putranto", "email": "s5.sdm.pkm@pindad.co.id", "strata": 5},
                        ],
                    },
                ],
            },
            {
                "div": {
                    "name": "Departemen Umum & Fasilitas",
                    "code": "DEPT-SDM-UM",
                    "desc": "Pengelolaan fasilitas, aset, dan keamanan",
                },
                "mgr": {"name": "Pandu Wirawan, S.E.", "email": "mgr.sdm.um@pindad.co.id"},
                "sdepts": [
                    {
                        "div": {"name": "Sub Dept. Fasilitas & Aset", "code": "SDEPT-SDM-FAS"},
                        "jmgr": {"name": "Rini Wulandari", "email": "jmgr.sdm.fas@pindad.co.id"},
                        "staff": [
                            {"name": "Surya Andika", "email": "s4.sdm.fas@pindad.co.id", "strata": 4},
                            {"name": "Tini Marlina", "email": "s5.sdm.fas@pindad.co.id", "strata": 5},
                        ],
                    },
                    {
                        "div": {"name": "Sub Dept. Keamanan & K3", "code": "SDEPT-SDM-K3"},
                        "jmgr": {"name": "Udin Fathurrohman", "email": "jmgr.sdm.k3@pindad.co.id"},
                        "staff": [
                            {"name": "Vivi Andriani", "email": "s4.sdm.k3@pindad.co.id", "strata": 4},
                            {"name": "Wawan Suherman", "email": "s5.sdm.k3@pindad.co.id", "strata": 5},
                        ],
                    },
                ],
            },
        ],
    },
    {
        "div": {
            "name": "Divisi Keuangan",
            "code": "DIV-KEU",
            "desc": "Pengelolaan keuangan, akuntansi, anggaran, dan treasury",
        },
        "vp": {"name": "Drs. Yusuf Rachman, M.M., Ak.", "email": "vp.keuangan@pindad.co.id"},
        "depts": [
            {
                "div": {
                    "name": "Departemen Akuntansi",
                    "code": "DEPT-KEU-AKT",
                    "desc": "Pembukuan dan pelaporan keuangan",
                },
                "mgr": {"name": "Ani Suryani, S.E., Ak.", "email": "mgr.keu.akt@pindad.co.id"},
                "sdepts": [
                    {
                        "div": {"name": "Sub Dept. Pembukuan", "code": "SDEPT-KEU-PBK"},
                        "jmgr": {"name": "Bayu Prasetyo", "email": "jmgr.keu.pbk@pindad.co.id"},
                        "staff": [
                            {"name": "Cici Novitasari", "email": "s4.keu.pbk@pindad.co.id", "strata": 4},
                            {"name": "Dodi Santoso", "email": "s5.keu.pbk@pindad.co.id", "strata": 5},
                        ],
                    },
                    {
                        "div": {"name": "Sub Dept. Pelaporan Keuangan", "code": "SDEPT-KEU-PLR"},
                        "jmgr": {"name": "Eni Hastuti", "email": "jmgr.keu.plr@pindad.co.id"},
                        "staff": [
                            {"name": "Fery Andrianto", "email": "s4.keu.plr@pindad.co.id", "strata": 4},
                            {"name": "Gita Lestari", "email": "s5.keu.plr@pindad.co.id", "strata": 5},
                        ],
                    },
                ],
            },
            {
                "div": {
                    "name": "Departemen Keuangan & Anggaran",
                    "code": "DEPT-KEU-ANG",
                    "desc": "Perencanaan anggaran, RKAP, dan treasury",
                },
                "mgr": {"name": "Harto Susilo, S.E., M.M.", "email": "mgr.keu.ang@pindad.co.id"},
                "sdepts": [
                    {
                        "div": {"name": "Sub Dept. RKAP & Anggaran", "code": "SDEPT-KEU-RKAP"},
                        "jmgr": {"name": "Isnaeni Rokhimah", "email": "jmgr.keu.rkap@pindad.co.id"},
                        "staff": [
                            {"name": "Jatmiko Prasetyo", "email": "s4.keu.rkap@pindad.co.id", "strata": 4},
                            {"name": "Kiki Febriani", "email": "s5.keu.rkap@pindad.co.id", "strata": 5},
                        ],
                    },
                    {
                        "div": {"name": "Sub Dept. Treasury", "code": "SDEPT-KEU-TRS"},
                        "jmgr": {"name": "Lukito Haryadi", "email": "jmgr.keu.trs@pindad.co.id"},
                        "staff": [
                            {"name": "Melati Putri", "email": "s4.keu.trs@pindad.co.id", "strata": 4},
                            {"name": "Novan Ardianto", "email": "s5.keu.trs@pindad.co.id", "strata": 5},
                        ],
                    },
                ],
            },
        ],
    },
    {
        "div": {
            "name": "Divisi Teknologi Informasi",
            "code": "DIV-TI",
            "desc": "Infrastruktur IT, pengembangan sistem, dan transformasi digital",
        },
        "vp": {"name": "Ir. Oddie Kurniawan, M.Kom.", "email": "vp.ti@pindad.co.id"},
        "depts": [
            {
                "div": {
                    "name": "Departemen Infrastruktur IT",
                    "code": "DEPT-TI-INF",
                    "desc": "Pengelolaan jaringan, server, dan keamanan siber",
                },
                "mgr": {"name": "Puspita Wulandari, S.Kom.", "email": "mgr.ti.inf@pindad.co.id"},
                "sdepts": [
                    {
                        "div": {"name": "Sub Dept. Network & Keamanan Siber", "code": "SDEPT-TI-NET"},
                        "jmgr": {"name": "Qolbu Ridho", "email": "jmgr.ti.net@pindad.co.id"},
                        "staff": [
                            {"name": "Rina Andriyani", "email": "s4.ti.net@pindad.co.id", "strata": 4},
                            {"name": "Sigit Prasetyo", "email": "s5.ti.net@pindad.co.id", "strata": 5},
                        ],
                    },
                    {
                        "div": {"name": "Sub Dept. Server & Cloud", "code": "SDEPT-TI-SRV"},
                        "jmgr": {"name": "Teguh Hartono", "email": "jmgr.ti.srv@pindad.co.id"},
                        "staff": [
                            {"name": "Uswatun Khasanah", "email": "s4.ti.srv@pindad.co.id", "strata": 4},
                            {"name": "Vicky Santoso", "email": "s5.ti.srv@pindad.co.id", "strata": 5},
                        ],
                    },
                ],
            },
            {
                "div": {
                    "name": "Departemen Pengembangan Sistem",
                    "code": "DEPT-TI-DEV",
                    "desc": "Pengembangan aplikasi enterprise dan digitalisasi proses bisnis",
                },
                "mgr": {"name": "Widi Astuti, S.T., M.Kom.", "email": "mgr.ti.dev@pindad.co.id"},
                "sdepts": [
                    {
                        "div": {"name": "Sub Dept. Backend Development", "code": "SDEPT-TI-BE"},
                        "jmgr": {"name": "Xander Setiabudi", "email": "jmgr.ti.be@pindad.co.id"},
                        "staff": [
                            {"name": "Yogi Firmansyah", "email": "s4.ti.be@pindad.co.id", "strata": 4},
                            {"name": "Zulfa Andini", "email": "s5.ti.be@pindad.co.id", "strata": 5},
                        ],
                    },
                    {
                        "div": {"name": "Sub Dept. Frontend & UX", "code": "SDEPT-TI-FE"},
                        "jmgr": {"name": "Aris Budiman", "email": "jmgr.ti.fe@pindad.co.id"},
                        "staff": [
                            {"name": "Bella Octaviani", "email": "s4.ti.fe@pindad.co.id", "strata": 4},
                            {"name": "Candra Laksono", "email": "s5.ti.fe@pindad.co.id", "strata": 5},
                        ],
                    },
                ],
            },
        ],
    },
    {
        "div": {
            "name": "Divisi Pengadaan & Logistik",
            "code": "DIV-PGL",
            "desc": "Pengadaan barang/jasa, manajemen vendor, dan logistik",
        },
        "vp": {"name": "Dewanto Suryo Wibowo, S.T., M.M.", "email": "vp.pengadaan@pindad.co.id"},
        "depts": [
            {
                "div": {
                    "name": "Departemen Pengadaan",
                    "code": "DEPT-PGL-PGD",
                    "desc": "Proses pengadaan dan manajemen vendor",
                },
                "mgr": {"name": "Elsa Fitriani, S.E.", "email": "mgr.pgl.pgd@pindad.co.id"},
                "sdepts": [
                    {
                        "div": {"name": "Sub Dept. Pembelian", "code": "SDEPT-PGL-PBL"},
                        "jmgr": {"name": "Fahmi Ramdhan", "email": "jmgr.pgl.pbl@pindad.co.id"},
                        "staff": [
                            {"name": "Ganda Permana", "email": "s4.pgl.pbl@pindad.co.id", "strata": 4},
                            {"name": "Hana Safitri", "email": "s5.pgl.pbl@pindad.co.id", "strata": 5},
                        ],
                    },
                    {
                        "div": {"name": "Sub Dept. Vendor Management", "code": "SDEPT-PGL-VMG"},
                        "jmgr": {"name": "Ilham Akbar", "email": "jmgr.pgl.vmg@pindad.co.id"},
                        "staff": [
                            {"name": "Juwita Maharani", "email": "s4.pgl.vmg@pindad.co.id", "strata": 4},
                            {"name": "Krisna Bayu", "email": "s5.pgl.vmg@pindad.co.id", "strata": 5},
                        ],
                    },
                ],
            },
            {
                "div": {
                    "name": "Departemen Logistik & Gudang",
                    "code": "DEPT-PGL-LOG",
                    "desc": "Pengelolaan gudang, inventori, dan distribusi material",
                },
                "mgr": {"name": "Lusi Rahayu, S.T.", "email": "mgr.pgl.log@pindad.co.id"},
                "sdepts": [
                    {
                        "div": {"name": "Sub Dept. Gudang & Inventori", "code": "SDEPT-PGL-GDG"},
                        "jmgr": {"name": "Musa Taufiq", "email": "jmgr.pgl.gdg@pindad.co.id"},
                        "staff": [
                            {"name": "Naomi Kristiani", "email": "s4.pgl.gdg@pindad.co.id", "strata": 4},
                            {"name": "Odi Suparman", "email": "s5.pgl.gdg@pindad.co.id", "strata": 5},
                        ],
                    },
                    {
                        "div": {"name": "Sub Dept. Distribusi Material", "code": "SDEPT-PGL-DST"},
                        "jmgr": {"name": "Putri Anggraini", "email": "jmgr.pgl.dst@pindad.co.id"},
                        "staff": [
                            {"name": "Ragil Saputra", "email": "s4.pgl.dst@pindad.co.id", "strata": 4},
                            {"name": "Sri Lestari", "email": "s5.pgl.dst@pindad.co.id", "strata": 5},
                        ],
                    },
                ],
            },
        ],
    },
    {
        "div": {
            "name": "Divisi Hukum & Kepatuhan",
            "code": "DIV-HKM",
            "desc": "Hukum perusahaan, kepatuhan regulasi, dan manajemen risiko",
        },
        "vp": {"name": "Tri Wahyuni, S.H., M.H.", "email": "vp.hukum@pindad.co.id"},
        "depts": [
            {
                "div": {
                    "name": "Departemen Hukum & Kontrak",
                    "code": "DEPT-HKM-HK",
                    "desc": "Perancangan kontrak dan litigasi",
                },
                "mgr": {"name": "Untung Setiawan, S.H.", "email": "mgr.hkm.hk@pindad.co.id"},
                "sdepts": [
                    {
                        "div": {"name": "Sub Dept. Hukum Perdata & Kontrak", "code": "SDEPT-HKM-HKT"},
                        "jmgr": {"name": "Veni Rahayu", "email": "jmgr.hkm.hkt@pindad.co.id"},
                        "staff": [
                            {"name": "Wisnu Aji", "email": "s4.hkm.hkt@pindad.co.id", "strata": 4},
                            {"name": "Yanti Kurniawati", "email": "s5.hkm.hkt@pindad.co.id", "strata": 5},
                        ],
                    },
                    {
                        "div": {"name": "Sub Dept. Litigasi", "code": "SDEPT-HKM-LTG"},
                        "jmgr": {"name": "Zaki Mubarak", "email": "jmgr.hkm.ltg@pindad.co.id"},
                        "staff": [
                            {"name": "Astrid Paramita", "email": "s4.hkm.ltg@pindad.co.id", "strata": 4},
                            {"name": "Bintang Pradana", "email": "s5.hkm.ltg@pindad.co.id", "strata": 5},
                        ],
                    },
                ],
            },
            {
                "div": {
                    "name": "Departemen Kepatuhan & Manajemen Risiko",
                    "code": "DEPT-HKM-KPT",
                    "desc": "Audit internal, kepatuhan regulasi, dan risk management",
                },
                "mgr": {"name": "Cahyo Purnomo, S.H., M.M.", "email": "mgr.hkm.kpt@pindad.co.id"},
                "sdepts": [
                    {
                        "div": {"name": "Sub Dept. Audit Internal", "code": "SDEPT-HKM-AI"},
                        "jmgr": {"name": "Desi Anggraeni", "email": "jmgr.hkm.ai@pindad.co.id"},
                        "staff": [
                            {"name": "Eko Prabowo", "email": "s4.hkm.ai@pindad.co.id", "strata": 4},
                            {"name": "Fitria Sari", "email": "s5.hkm.ai@pindad.co.id", "strata": 5},
                        ],
                    },
                    {
                        "div": {"name": "Sub Dept. Regulasi & Kepatuhan", "code": "SDEPT-HKM-REG"},
                        "jmgr": {"name": "Gunadi Prasetyo", "email": "jmgr.hkm.reg@pindad.co.id"},
                        "staff": [
                            {"name": "Hesti Wulandari", "email": "s4.hkm.reg@pindad.co.id", "strata": 4},
                            {"name": "Ibnu Hajar", "email": "s5.hkm.reg@pindad.co.id", "strata": 5},
                        ],
                    },
                ],
            },
        ],
    },
]

# ── KPI Indicators ─────────────────────────────────────────────────────────────
KPI_INDICATORS = [
    # Financial
    {"code": "KPI-REV-001", "name": "Realisasi Pendapatan", "category": KPICategory.FINANCIAL,
     "unit": "Rp Miliar", "weight": 30, "desc": "Pencapaian target pendapatan tahunan"},
    {"code": "KPI-EBIT-001", "name": "EBIT Margin", "category": KPICategory.FINANCIAL,
     "unit": "%", "weight": 20, "desc": "Efisiensi operasional terhadap pendapatan"},
    {"code": "KPI-RKAP-001", "name": "Penyerapan Anggaran RKAP", "category": KPICategory.FINANCIAL,
     "unit": "%", "weight": 15, "desc": "Realisasi penyerapan anggaran terhadap RKAP"},
    # Customer
    {"code": "KPI-OTD-001", "name": "On-Time Delivery Rate", "category": KPICategory.CUSTOMER,
     "unit": "%", "weight": 25, "desc": "Persentase pengiriman tepat waktu"},
    {"code": "KPI-CSAT-001", "name": "Customer Satisfaction Score", "category": KPICategory.CUSTOMER,
     "unit": "score (1-5)", "weight": 15, "desc": "Indeks kepuasan pelanggan"},
    {"code": "KPI-DEFECT-001", "name": "Product Defect Rate", "category": KPICategory.CUSTOMER,
     "unit": "%", "weight": 20, "desc": "Tingkat produk cacat terhadap total produksi"},
    # Internal Process
    {"code": "KPI-OEE-001", "name": "Overall Equipment Effectiveness", "category": KPICategory.INTERNAL_PROCESS,
     "unit": "%", "weight": 20, "desc": "Efektivitas pemanfaatan mesin produksi"},
    {"code": "KPI-UPTIME-001", "name": "System Uptime IT", "category": KPICategory.INTERNAL_PROCESS,
     "unit": "%", "weight": 15, "desc": "Ketersediaan sistem IT"},
    {"code": "KPI-PROC-001", "name": "Procurement Lead Time", "category": KPICategory.INTERNAL_PROCESS,
     "unit": "hari", "weight": 10, "desc": "Waktu rata-rata proses pengadaan"},
    # Learning & Growth
    {"code": "KPI-TRAIN-001", "name": "Training Hours per Employee", "category": KPICategory.LEARNING_GROWTH,
     "unit": "jam/org", "weight": 10, "desc": "Rata-rata jam pelatihan per karyawan"},
    {"code": "KPI-ESAT-001", "name": "Employee Satisfaction Index", "category": KPICategory.LEARNING_GROWTH,
     "unit": "score (1-5)", "weight": 15, "desc": "Indeks kepuasan dan engagement karyawan"},
    {"code": "KPI-INNO-001", "name": "Inovasi & Improvement Ideas", "category": KPICategory.LEARNING_GROWTH,
     "unit": "ide/tahun", "weight": 10, "desc": "Jumlah usulan perbaikan yang diimplementasikan"},
]


# ══════════════════════════════════════════════════════════════════════════════
# HELPER FUNCTIONS
# ══════════════════════════════════════════════════════════════════════════════

def _make_division(name: str, code: str, desc: str | None, parent) -> Division:
    return Division(
        name=name,
        code=code,
        description=desc,
        parent_id=parent.id if parent else None,
    )


def _make_position(title: str, code: str, level: int, division: Division) -> Position:
    return Position(title=title, code=code, level=level, division_id=division.id)


def _make_user(
    name: str,
    email: str,
    role: UserRole,
    division: Division,
    position: Position,
    manager=None,
) -> User:
    return User(
        employee_id=_emp_id(),
        full_name=name,
        email=email,
        hashed_password=hash_password(DEFAULT_PASSWORD),
        role=role,
        is_active=True,
        is_deleted=False,
        division_id=division.id,
        position_id=position.id,
        manager_id=manager.id if manager else None,
    )


# ══════════════════════════════════════════════════════════════════════════════
# MAIN SEED FUNCTION
# ══════════════════════════════════════════════════════════════════════════════

async def seed() -> None:
    hashed_pw = hash_password(DEFAULT_PASSWORD)

    async with AsyncSessionLocal() as db:
        print("=" * 60)
        print("  Seeding PT Pindad (Persero) — Struktur Organisasi")
        print("=" * 60)

        # ── System Admin (tidak dalam hierarki organisasi) ─────────────────────
        root_div = Division(
            name="PT Pindad (Persero)",
            code="PINDAD",
            description="Perusahaan Industri Pertahanan Indonesia",
            parent_id=None,
        )
        db.add(root_div)
        await db.flush()

        pos_sysadmin = _make_position("System Administrator", "POS-SYSADMIN", 10, root_div)
        db.add(pos_sysadmin)
        await db.flush()

        sysadmin = User(
            employee_id=_emp_id(),
            full_name="Administrator Sistem",
            email="admin@pindad.co.id",
            hashed_password=hashed_pw,
            role=UserRole.SUPER_ADMIN,
            is_active=True,
            is_deleted=False,
            division_id=root_div.id,
            position_id=pos_sysadmin.id,
        )
        db.add(sysadmin)
        await db.flush()
        print(f"\n[SYSTEM] admin@pindad.co.id (SUPER_ADMIN)")

        # ── Direksi / BOD ─────────────────────────────────────────────────────
        print("\n[DIREKSI]")
        bod_positions = {
            "Direktur Utama": ("POS-DIRUT", 10, UserRole.SUPER_ADMIN),
            "Direktur Produksi": ("POS-DIRPROD", 9, UserRole.ADMIN),
            "Direktur Keuangan & Administrasi": ("POS-DIRKEU", 9, UserRole.ADMIN),
            "Direktur Sumber Daya Manusia": ("POS-DIRSDM", 9, UserRole.ADMIN),
            "Direktur Bisnis & Pemasaran": ("POS-DIRBIS", 9, UserRole.ADMIN),
        }
        bod_users_data = [
            ("Dr. Ir. Budi Santoso, MBA", "dir.utama@pindad.co.id", "Direktur Utama"),
            ("Ir. Agus Wibowo, M.T.", "dir.produksi@pindad.co.id", "Direktur Produksi"),
            ("Dra. Sari Indrawati, M.M.", "dir.keuangan@pindad.co.id", "Direktur Keuangan & Administrasi"),
            ("Drs. Haryono Susanto, M.Si.", "dir.sdm@pindad.co.id", "Direktur Sumber Daya Manusia"),
            ("Ir. Rina Marlinda, M.B.A.", "dir.bisnis@pindad.co.id", "Direktur Bisnis & Pemasaran"),
        ]

        bod_pos_objs: dict[str, Position] = {}
        for title, (code, level, _) in bod_positions.items():
            pos = _make_position(title, code, level, root_div)
            db.add(pos)
            bod_pos_objs[title] = pos
        await db.flush()

        # Direktur Utama selalu urutan pertama → dirut=None saat dibuat → manager_id=None
        # Direktur lain dibuat setelah dirut di-set → manager_id=dirut.id
        dirut: User | None = None
        for name, email, title in bod_users_data:
            _, _, role = bod_positions[title]
            user = User(
                employee_id=_emp_id(),
                full_name=name,
                email=email,
                hashed_password=hashed_pw,
                role=role,
                is_active=True,
                is_deleted=False,
                division_id=root_div.id,
                position_id=bod_pos_objs[title].id,
                manager_id=dirut.id if dirut else None,
            )
            db.add(user)
            await db.flush()
            if title == "Direktur Utama":
                dirut = user
            print(f"  {email:50s} ({role.value})")

        # ── Divisi Produksi ────────────────────────────────────────────────────
        print("\n[DIVISI PRODUKSI — General Manager]")

        for d_data in PROD_DIVISIONS:
            dv = d_data["div"]
            gm_data = d_data["gm"]

            # Buat division
            division = _make_division(dv["name"], dv["code"], dv.get("desc"), root_div)
            db.add(division)
            await db.flush()

            # Posisi GM
            pos_gm_code = f"POS-GM-{dv['code']}"
            pos_gm = _make_position("General Manager", pos_gm_code, 8, division)
            db.add(pos_gm)
            await db.flush()

            # User GM
            gm_user = User(
                employee_id=_emp_id(),
                full_name=gm_data["name"],
                email=gm_data["email"],
                hashed_password=hashed_pw,
                role=UserRole.MANAGER,
                is_active=True,
                is_deleted=False,
                division_id=division.id,
                position_id=pos_gm.id,
                manager_id=dirut.id if dirut else None,
            )
            db.add(gm_user)
            await db.flush()
            print(f"  {gm_data['email']:50s} GM  → {dv['name']}")

            # Buat departemen
            for dept_data in d_data["depts"]:
                dept_dv = dept_data["div"]
                mgr_data = dept_data["mgr"]

                dept_div = _make_division(dept_dv["name"], dept_dv["code"], dept_dv.get("desc"), division)
                db.add(dept_div)
                await db.flush()

                pos_mgr_code = f"POS-MGR-{dept_dv['code']}"
                pos_mgr = _make_position("Manager", pos_mgr_code, 6, dept_div)
                db.add(pos_mgr)
                await db.flush()

                mgr_user = _make_user(
                    mgr_data["name"], mgr_data["email"],
                    UserRole.MANAGER, dept_div, pos_mgr, gm_user,
                )
                db.add(mgr_user)
                await db.flush()

                # Buat sub-departemen
                for sd_data in dept_data["sdepts"]:
                    sd_dv = sd_data["div"]
                    jmgr_data = sd_data["jmgr"]

                    sd_div = _make_division(sd_dv["name"], sd_dv["code"], None, dept_div)
                    db.add(sd_div)
                    await db.flush()

                    pos_jm_code = f"POS-JM-{sd_dv['code']}"
                    pos_jm = _make_position("Junior Manager", pos_jm_code, 4, sd_div)
                    db.add(pos_jm)
                    await db.flush()

                    jm_user = _make_user(
                        jmgr_data["name"], jmgr_data["email"],
                        UserRole.MANAGER, sd_div, pos_jm, mgr_user,
                    )
                    db.add(jm_user)
                    await db.flush()

                    for st in sd_data["staff"]:
                        level = 2 if st["strata"] == 4 else 1
                        title = f"Staf Strata {st['strata']}"
                        pos_code = f"POS-S{st['strata']}-{sd_dv['code']}"
                        pos_st = _make_position(title, pos_code, level, sd_div)
                        db.add(pos_st)
                        await db.flush()

                        st_user = _make_user(
                            st["name"], st["email"],
                            UserRole.EMPLOYEE, sd_div, pos_st, jm_user,
                        )
                        db.add(st_user)
                        await db.flush()

        # ── Divisi Support ─────────────────────────────────────────────────────
        print("\n[DIVISI SUPPORT — Vice President]")

        for d_data in SUPP_DIVISIONS:
            dv = d_data["div"]
            vp_data = d_data["vp"]

            division = _make_division(dv["name"], dv["code"], dv.get("desc"), root_div)
            db.add(division)
            await db.flush()

            pos_vp_code = f"POS-VP-{dv['code']}"
            pos_vp = _make_position("Vice President", pos_vp_code, 8, division)
            db.add(pos_vp)
            await db.flush()

            vp_user = User(
                employee_id=_emp_id(),
                full_name=vp_data["name"],
                email=vp_data["email"],
                hashed_password=hashed_pw,
                role=UserRole.MANAGER,
                is_active=True,
                is_deleted=False,
                division_id=division.id,
                position_id=pos_vp.id,
                manager_id=dirut.id if dirut else None,
            )
            db.add(vp_user)
            await db.flush()
            print(f"  {vp_data['email']:50s} VP  → {dv['name']}")

            for dept_data in d_data["depts"]:
                dept_dv = dept_data["div"]
                mgr_data = dept_data["mgr"]

                dept_div = _make_division(dept_dv["name"], dept_dv["code"], dept_dv.get("desc"), division)
                db.add(dept_div)
                await db.flush()

                pos_mgr_code = f"POS-MGR-{dept_dv['code']}"
                pos_mgr = _make_position("Manager", pos_mgr_code, 6, dept_div)
                db.add(pos_mgr)
                await db.flush()

                mgr_user = _make_user(
                    mgr_data["name"], mgr_data["email"],
                    UserRole.MANAGER, dept_div, pos_mgr, vp_user,
                )
                db.add(mgr_user)
                await db.flush()

                for sd_data in dept_data["sdepts"]:
                    sd_dv = sd_data["div"]
                    jmgr_data = sd_data["jmgr"]

                    sd_div = _make_division(sd_dv["name"], sd_dv["code"], None, dept_div)
                    db.add(sd_div)
                    await db.flush()

                    pos_jm_code = f"POS-JM-{sd_dv['code']}"
                    pos_jm = _make_position("Junior Manager", pos_jm_code, 4, sd_div)
                    db.add(pos_jm)
                    await db.flush()

                    jm_user = _make_user(
                        jmgr_data["name"], jmgr_data["email"],
                        UserRole.MANAGER, sd_div, pos_jm, mgr_user,
                    )
                    db.add(jm_user)
                    await db.flush()

                    for st in sd_data["staff"]:
                        level = 2 if st["strata"] == 4 else 1
                        title = f"Staf Strata {st['strata']}"
                        pos_code = f"POS-S{st['strata']}-{sd_dv['code']}"
                        pos_st = _make_position(title, pos_code, level, sd_div)
                        db.add(pos_st)
                        await db.flush()

                        st_user = _make_user(
                            st["name"], st["email"],
                            UserRole.EMPLOYEE, sd_div, pos_st, jm_user,
                        )
                        db.add(st_user)
                        await db.flush()

        # ── KPI Indicators ─────────────────────────────────────────────────────
        print("\n[KPI INDICATORS]")
        for k in KPI_INDICATORS:
            kpi = KPIIndicator(
                code=k["code"],
                name=k["name"],
                description=k.get("desc"),
                category=k["category"],
                kpi_type=KPIType.QUANTITATIVE,
                unit=k["unit"],
                weight=k["weight"],
                is_active=True,
            )
            db.add(kpi)
        await db.flush()
        print(f"  {len(KPI_INDICATORS)} KPI indicators created")

        await db.commit()

        # ── Summary ────────────────────────────────────────────────────────────
        print("\n" + "=" * 60)
        print("  SEED BERHASIL!")
        print("=" * 60)
        print(f"\n  Total employee ID dibuat: {_emp_seq}")
        print("\n  Akun Login (password: Pindad@2026)")
        print("  " + "─" * 56)
        print(f"  {'Role':<14} {'Email':<40} {'Jabatan'}")
        print("  " + "─" * 56)
        _creds = [
            ("SUPER_ADMIN", "admin@pindad.co.id", "System Admin"),
            ("SUPER_ADMIN", "dir.utama@pindad.co.id", "Direktur Utama"),
            ("ADMIN", "dir.produksi@pindad.co.id", "Direktur Produksi"),
            ("ADMIN", "dir.keuangan@pindad.co.id", "Direktur Keuangan"),
            ("ADMIN", "dir.sdm@pindad.co.id", "Direktur SDM"),
            ("MANAGER", "gm.senjata@pindad.co.id", "GM Divisi Senjata"),
            ("MANAGER", "vp.ti@pindad.co.id", "VP Divisi TI"),
            ("MANAGER", "mgr.sjt.prd@pindad.co.id", "Manager Dept. Produksi Senjata"),
            ("MANAGER", "jmgr.sjt.mch@pindad.co.id", "Junior Manager Sub Machining"),
            ("EMPLOYEE", "s4.sjt.mch@pindad.co.id", "Staf Strata 4"),
            ("EMPLOYEE", "s5.sjt.mch@pindad.co.id", "Staf Strata 5"),
        ]
        for role, email, jabatan in _creds:
            print(f"  {role:<14} {email:<40} {jabatan}")
        print("  " + "─" * 56)
        print("\n  Login endpoint: POST /api/v1/auth/login")
        print("  Field: username=<email>, password=Pindad@2026")
        print()



# ══════════════════════════════════════════════════════════════════════════════
# WORK CARD SEED DATA — PSN / PMN / Team Leader
# ══════════════════════════════════════════════════════════════════════════════

def _today_plus(days: int) -> date:
    return date.today() + timedelta(days=days)


# Template work card — dibuat berdasarkan proyek nyata PT Pindad
# created_by_id dan assignee_id akan di-resolve saat runtime
WORK_CARD_TEMPLATES = [
    # ── PSN — Proyek Strategis Nasional ──────────────────────────────────────
    {
        "card_number":   "WC-PSN-2026-001",
        "title":         "[PSN] Pengembangan Sistem Senjata Kaliber 12.7mm Generasi III",
        "description":   (
            "Proyek Strategis Nasional: R&D sistem senjata kaliber 12.7mm generasi III "
            "sesuai Perpres No. 38/2026 tentang PSN Industri Pertahanan. "
            "Target: prototype siap uji coba Q4 2026."
        ),
        "priority":      WorkCardPriority.CRITICAL,
        "project_type":  ProjectType.PSN,
        "status":        WorkCardStatus.DRAFT,
        "planned_start": _today_plus(0),
        "planned_end":   _today_plus(180),
        "progress_pct":  0,
        "assignee_email": "gm.senjata@pindad.co.id",
        "created_by_email": "dir.produksi@pindad.co.id",
    },
    {
        "card_number":   "WC-PSN-2026-002",
        "title":         "[PSN] Riset Material Komposit Armor Kendaraan Tempur",
        "description":   (
            "PSN: penelitian material komposit nano-ceramic ringan berkekuatan tinggi "
            "untuk armor kendaraan tempur Harimau & Badak generasi berikutnya. "
            "Kerjasama dengan BPPT dan Kemhan."
        ),
        "priority":      WorkCardPriority.HIGH,
        "project_type":  ProjectType.PSN,
        "status":        WorkCardStatus.DRAFT,
        "planned_start": _today_plus(14),
        "planned_end":   _today_plus(270),
        "progress_pct":  0,
        "assignee_email": "gm.kendaraan@pindad.co.id",
        "created_by_email": "dir.produksi@pindad.co.id",
    },
    {
        "card_number":   "WC-PSN-2026-003",
        "title":         "[PSN] Pengembangan Amunisi Guided Mortar 81mm",
        "description":   (
            "PSN: pengembangan amunisi mortir 81mm berpemandu (guided mortar) "
            "untuk meningkatkan akurasi tembakan. Target: MoU dengan TNI-AD Q3 2026."
        ),
        "priority":      WorkCardPriority.HIGH,
        "project_type":  ProjectType.PSN,
        "status":        WorkCardStatus.DRAFT,
        "planned_start": _today_plus(30),
        "planned_end":   _today_plus(210),
        "progress_pct":  0,
        "assignee_email": "gm.amunisi@pindad.co.id",
        "created_by_email": "dir.produksi@pindad.co.id",
    },

    # ── PMN — Penyertaan Modal Negara ─────────────────────────────────────────
    {
        "card_number":   "WC-PMN-2026-001",
        "title":         "[PMN] Modernisasi Lini Produksi Amunisi Kaliber Kecil",
        "description":   (
            "PMN: modernisasi lini produksi amunisi kaliber kecil (5.56mm & 7.62mm) "
            "menggunakan dana PMN APBN 2026 sebesar Rp 1,2 Triliun. "
            "Target: kapasitas produksi +40% dari 80 juta butir/tahun."
        ),
        "priority":      WorkCardPriority.HIGH,
        "project_type":  ProjectType.PMN,
        "status":        WorkCardStatus.DRAFT,
        "planned_start": _today_plus(0),
        "planned_end":   _today_plus(365),
        "progress_pct":  0,
        "assignee_email": "gm.amunisi@pindad.co.id",
        "created_by_email": "dir.produksi@pindad.co.id",
    },
    {
        "card_number":   "WC-PMN-2026-002",
        "title":         "[PMN] Pengadaan 12 Unit Mesin CNC 5-Axis Presisi Tinggi",
        "description":   (
            "PMN: pengadaan 12 unit mesin CNC multi-axis untuk workshop machining presisi. "
            "Dana PMN Rp 480 Miliar. Vendor: DMG Mori (Jepang). "
            "Target komisioning: Q3 2026."
        ),
        "priority":      WorkCardPriority.HIGH,
        "project_type":  ProjectType.PMN,
        "status":        WorkCardStatus.DRAFT,
        "planned_start": _today_plus(7),
        "planned_end":   _today_plus(270),
        "progress_pct":  0,
        "assignee_email": "mgr.msn.eng@pindad.co.id",
        "created_by_email": "dir.produksi@pindad.co.id",
    },
    {
        "card_number":   "WC-PMN-2026-003",
        "title":         "[PMN] Pembangunan Gedung R&D Terpadu",
        "description":   (
            "PMN: pembangunan gedung Research & Development terpadu seluas 8.000 m2 "
            "di kompleks Divisi Senjata. Dana PMN Rp 320 Miliar. "
            "Target groundbreaking: Juli 2026."
        ),
        "priority":      WorkCardPriority.MEDIUM,
        "project_type":  ProjectType.PMN,
        "status":        WorkCardStatus.DRAFT,
        "planned_start": _today_plus(30),
        "planned_end":   _today_plus(548),
        "progress_pct":  0,
        "assignee_email": "vp.sdm@pindad.co.id",
        "created_by_email": "dir.keuangan@pindad.co.id",
    },

    # ── Team Leader — Proyek Internal ─────────────────────────────────────────
    {
        "card_number":   "WC-TL-2026-001",
        "title":         "[TL] Penyusunan SOP Inspeksi Kualitas Senjata v2.0",
        "description":   (
            "Proyek Team Leader: revisi dan standardisasi SOP inspeksi kualitas "
            "untuk lini produksi senjata. Mengacu pada ISO 9001:2015 dan "
            "standar STANAG NATO. Target pengesahan: Agustus 2026."
        ),
        "priority":      WorkCardPriority.MEDIUM,
        "project_type":  ProjectType.TEAM_LEADER,
        "status":        WorkCardStatus.DRAFT,
        "planned_start": _today_plus(0),
        "planned_end":   _today_plus(60),
        "progress_pct":  0,
        "assignee_email": "mgr.sjt.qc@pindad.co.id",
        "created_by_email": "gm.senjata@pindad.co.id",
    },
    {
        "card_number":   "WC-TL-2026-002",
        "title":         "[TL] Program Pelatihan K3 Triwulan III 2026",
        "description":   (
            "Proyek Team Leader: program pelatihan Keselamatan & Kesehatan Kerja "
            "untuk 200 karyawan divisi produksi. Sertifikasi K3 Umum & K3 Khusus. "
            "Target: zero accident rate terjaga."
        ),
        "priority":      WorkCardPriority.LOW,
        "project_type":  ProjectType.TEAM_LEADER,
        "status":        WorkCardStatus.DRAFT,
        "planned_start": _today_plus(14),
        "planned_end":   _today_plus(45),
        "progress_pct":  0,
        "assignee_email": "jmgr.sdm.k3@pindad.co.id",
        "created_by_email": "vp.sdm@pindad.co.id",
    },
    {
        "card_number":   "WC-TL-2026-003",
        "title":         "[TL] Optimasi Layout Gudang Spare Parts Kendaraan",
        "description":   (
            "Proyek Team Leader: redesign layout gudang spare parts kendaraan "
            "menggunakan metode 5S + Kaizen. Target: efisiensi pengambilan barang +30%, "
            "waktu picking -25%."
        ),
        "priority":      WorkCardPriority.MEDIUM,
        "project_type":  ProjectType.TEAM_LEADER,
        "status":        WorkCardStatus.DRAFT,
        "planned_start": _today_plus(7),
        "planned_end":   _today_plus(90),
        "progress_pct":  0,
        "assignee_email": "jmgr.kdr.sp@pindad.co.id",
        "created_by_email": "gm.kendaraan@pindad.co.id",
    },
    {
        "card_number":   "WC-TL-2026-004",
        "title":         "[TL] Digitalisasi Sistem Monitoring Mesin Produksi (IoT)",
        "description":   (
            "Proyek Team Leader Divisi TI: pemasangan sensor IoT pada 50 mesin produksi "
            "utama untuk real-time monitoring OEE (Overall Equipment Effectiveness). "
            "Integrasi dengan dashboard PMP Horizon."
        ),
        "priority":      WorkCardPriority.HIGH,
        "project_type":  ProjectType.TEAM_LEADER,
        "status":        WorkCardStatus.DRAFT,
        "planned_start": _today_plus(21),
        "planned_end":   _today_plus(120),
        "progress_pct":  0,
        "assignee_email": "mgr.ti.inf@pindad.co.id",
        "created_by_email": "vp.ti@pindad.co.id",
    },
]


async def seed_work_cards(db, created_by_email_default: str | None = None) -> int:
    """
    Seed work card data dengan klasifikasi PSN / PMN / Team Leader.
    Idempotent — skip work card yang sudah ada (berdasarkan card_number).
    Returns: jumlah work card baru yang dibuat.
    """
    count = 0
    for tmpl in WORK_CARD_TEMPLATES:
        # Cek idempotency
        existing = await db.execute(
            select(WorkCard).where(WorkCard.card_number == tmpl["card_number"])
        )
        if existing.scalar_one_or_none():
            print(f"  [SKIP] {tmpl['card_number']} — sudah ada")
            continue

        # Resolve assignee
        assignee_id = None
        assignee_email = tmpl.get("assignee_email")
        if assignee_email:
            res = await db.execute(select(User).where(User.email == assignee_email))
            usr = res.scalar_one_or_none()
            if usr:
                assignee_id = usr.id
            else:
                print(f"  [WARN] Assignee {assignee_email} tidak ditemukan — assignee_id = NULL")

        # Resolve created_by
        created_by_email = tmpl.get("created_by_email") or created_by_email_default
        created_by_id = None
        if created_by_email:
            res = await db.execute(select(User).where(User.email == created_by_email))
            usr = res.scalar_one_or_none()
            if usr:
                created_by_id = usr.id
            else:
                print(f"  [WARN] Creator {created_by_email} tidak ditemukan")

        if not created_by_id:
            # Fallback: gunakan super admin / admin pertama yang ditemukan
            res = await db.execute(
                select(User).where(User.role.in_([UserRole.SUPER_ADMIN, UserRole.ADMIN])).limit(1)
            )
            fallback = res.scalar_one_or_none()
            if fallback:
                created_by_id = fallback.id
            else:
                print(f"  [ERROR] Tidak ada user admin — skip {tmpl['card_number']}")
                continue

        wc = WorkCard(
            card_number=tmpl["card_number"],
            title=tmpl["title"],
            description=tmpl.get("description"),
            priority=tmpl["priority"],
            project_type=tmpl["project_type"],
            status=tmpl["status"],
            planned_start=tmpl["planned_start"],
            planned_end=tmpl["planned_end"],
            progress_pct=tmpl.get("progress_pct", 0),
            created_by_id=created_by_id,
            assignee_id=assignee_id,
        )
        db.add(wc)
        await db.flush()
        count += 1

        label = tmpl["project_type"].value.upper()
        print(f"  [{label:11}] {tmpl['card_number']} — {tmpl['title'][:55]}")

    return count


# ══════════════════════════════════════════════════════════════════════════════
# MAIN SEED FUNCTION  (diperbarui: sekarang termasuk work cards)
# ══════════════════════════════════════════════════════════════════════════════

async def seed() -> None:
    hashed_pw = hash_password(DEFAULT_PASSWORD)

    async with AsyncSessionLocal() as db:
        print("=" * 60)
        print("  Seeding PT Pindad (Persero) — Struktur Organisasi")
        print("=" * 60)

        # ── System Admin (tidak dalam hierarki organisasi) ─────────────────────
        root_div = Division(
            name="PT Pindad (Persero)",
            code="PINDAD",
            description="Perusahaan Industri Pertahanan Indonesia",
            parent_id=None,
        )
        db.add(root_div)
        await db.flush()

        pos_sysadmin = _make_position("System Administrator", "POS-SYSADMIN", 10, root_div)
        db.add(pos_sysadmin)
        await db.flush()

        sysadmin = User(
            employee_id=_emp_id(),
            full_name="Administrator Sistem",
            email="admin@pindad.co.id",
            hashed_password=hashed_pw,
            role=UserRole.SUPER_ADMIN,
            is_active=True,
            is_deleted=False,
            division_id=root_div.id,
            position_id=pos_sysadmin.id,
        )
        db.add(sysadmin)
        await db.flush()
        print(f"\n[SYSTEM] admin@pindad.co.id (SUPER_ADMIN)")

        # ── Direksi / BOD ─────────────────────────────────────────────────────
        print("\n[DIREKSI]")
        bod_positions = {
            "Direktur Utama": ("POS-DIRUT", 10, UserRole.SUPER_ADMIN),
            "Direktur Produksi": ("POS-DIRPROD", 9, UserRole.ADMIN),
            "Direktur Keuangan & Administrasi": ("POS-DIRKEU", 9, UserRole.ADMIN),
            "Direktur Sumber Daya Manusia": ("POS-DIRSDM", 9, UserRole.ADMIN),
            "Direktur Bisnis & Pemasaran": ("POS-DIRBIS", 9, UserRole.ADMIN),
        }
        bod_users_data = [
            ("Dr. Ir. Budi Santoso, MBA", "dir.utama@pindad.co.id", "Direktur Utama"),
            ("Ir. Agus Wibowo, M.T.", "dir.produksi@pindad.co.id", "Direktur Produksi"),
            ("Dra. Sari Indrawati, M.M.", "dir.keuangan@pindad.co.id", "Direktur Keuangan & Administrasi"),
            ("Drs. Haryono Susanto, M.Si.", "dir.sdm@pindad.co.id", "Direktur Sumber Daya Manusia"),
            ("Ir. Rina Marlinda, M.B.A.", "dir.bisnis@pindad.co.id", "Direktur Bisnis & Pemasaran"),
        ]

        bod_pos_objs: dict[str, Position] = {}
        for title, (code, level, _) in bod_positions.items():
            pos = _make_position(title, code, level, root_div)
            db.add(pos)
            bod_pos_objs[title] = pos
        await db.flush()

        dirut: User | None = None
        for name, email, title in bod_users_data:
            _, _, role = bod_positions[title]
            user = User(
                employee_id=_emp_id(),
                full_name=name,
                email=email,
                hashed_password=hashed_pw,
                role=role,
                is_active=True,
                is_deleted=False,
                division_id=root_div.id,
                position_id=bod_pos_objs[title].id,
                manager_id=dirut.id if dirut else None,
            )
            db.add(user)
            await db.flush()
            if title == "Direktur Utama":
                dirut = user
            print(f"  {email:50s} ({role.value})")

        # ── Divisi Produksi ────────────────────────────────────────────────────
        print("\n[DIVISI PRODUKSI — General Manager]")

        for d_data in PROD_DIVISIONS:
            dv = d_data["div"]
            gm_data = d_data["gm"]

            division = _make_division(dv["name"], dv["code"], dv.get("desc"), root_div)
            db.add(division)
            await db.flush()

            pos_gm_code = f"POS-GM-{dv['code']}"
            pos_gm = _make_position("General Manager", pos_gm_code, 8, division)
            db.add(pos_gm)
            await db.flush()

            gm_user = User(
                employee_id=_emp_id(),
                full_name=gm_data["name"],
                email=gm_data["email"],
                hashed_password=hashed_pw,
                role=UserRole.MANAGER,
                is_active=True,
                is_deleted=False,
                division_id=division.id,
                position_id=pos_gm.id,
                manager_id=dirut.id if dirut else None,
            )
            db.add(gm_user)
            await db.flush()
            print(f"  {gm_data['email']:50s} GM  -> {dv['name']}")

            for dept_data in d_data["depts"]:
                dept_dv = dept_data["div"]
                mgr_data = dept_data["mgr"]

                dept_div = _make_division(dept_dv["name"], dept_dv["code"], dept_dv.get("desc"), division)
                db.add(dept_div)
                await db.flush()

                pos_mgr_code = f"POS-MGR-{dept_dv['code']}"
                pos_mgr = _make_position("Manager", pos_mgr_code, 6, dept_div)
                db.add(pos_mgr)
                await db.flush()

                mgr_user = _make_user(
                    mgr_data["name"], mgr_data["email"],
                    UserRole.MANAGER, dept_div, pos_mgr, gm_user,
                )
                db.add(mgr_user)
                await db.flush()

                for sd_data in dept_data["sdepts"]:
                    sd_dv = sd_data["div"]
                    jmgr_data = sd_data["jmgr"]

                    sd_div = _make_division(sd_dv["name"], sd_dv["code"], None, dept_div)
                    db.add(sd_div)
                    await db.flush()

                    pos_jm_code = f"POS-JM-{sd_dv['code']}"
                    pos_jm = _make_position("Junior Manager", pos_jm_code, 4, sd_div)
                    db.add(pos_jm)
                    await db.flush()

                    jm_user = _make_user(
                        jmgr_data["name"], jmgr_data["email"],
                        UserRole.MANAGER, sd_div, pos_jm, mgr_user,
                    )
                    db.add(jm_user)
                    await db.flush()

                    for st in sd_data["staff"]:
                        level = 2 if st["strata"] == 4 else 1
                        title = f"Staf Strata {st['strata']}"
                        pos_code = f"POS-S{st['strata']}-{sd_dv['code']}"
                        pos_st = _make_position(title, pos_code, level, sd_div)
                        db.add(pos_st)
                        await db.flush()

                        st_user = _make_user(
                            st["name"], st["email"],
                            UserRole.EMPLOYEE, sd_div, pos_st, jm_user,
                        )
                        db.add(st_user)
                        await db.flush()

        # ── Divisi Support ─────────────────────────────────────────────────────
        print("\n[DIVISI SUPPORT — Vice President]")

        for d_data in SUPP_DIVISIONS:
            dv = d_data["div"]
            vp_data = d_data["vp"]

            division = _make_division(dv["name"], dv["code"], dv.get("desc"), root_div)
            db.add(division)
            await db.flush()

            pos_vp_code = f"POS-VP-{dv['code']}"
            pos_vp = _make_position("Vice President", pos_vp_code, 8, division)
            db.add(pos_vp)
            await db.flush()

            vp_user = User(
                employee_id=_emp_id(),
                full_name=vp_data["name"],
                email=vp_data["email"],
                hashed_password=hashed_pw,
                role=UserRole.MANAGER,
                is_active=True,
                is_deleted=False,
                division_id=division.id,
                position_id=pos_vp.id,
                manager_id=dirut.id if dirut else None,
            )
            db.add(vp_user)
            await db.flush()
            print(f"  {vp_data['email']:50s} VP  -> {dv['name']}")

            for dept_data in d_data["depts"]:
                dept_dv = dept_data["div"]
                mgr_data = dept_data["mgr"]

                dept_div = _make_division(dept_dv["name"], dept_dv["code"], dept_dv.get("desc"), division)
                db.add(dept_div)
                await db.flush()

                pos_mgr_code = f"POS-MGR-{dept_dv['code']}"
                pos_mgr = _make_position("Manager", pos_mgr_code, 6, dept_div)
                db.add(pos_mgr)
                await db.flush()

                mgr_user = _make_user(
                    mgr_data["name"], mgr_data["email"],
                    UserRole.MANAGER, dept_div, pos_mgr, vp_user,
                )
                db.add(mgr_user)
                await db.flush()

                for sd_data in dept_data["sdepts"]:
                    sd_dv = sd_data["div"]
                    jmgr_data = sd_data["jmgr"]

                    sd_div = _make_division(sd_dv["name"], sd_dv["code"], None, dept_div)
                    db.add(sd_div)
                    await db.flush()

                    pos_jm_code = f"POS-JM-{sd_dv['code']}"
                    pos_jm = _make_position("Junior Manager", pos_jm_code, 4, sd_div)
                    db.add(pos_jm)
                    await db.flush()

                    jm_user = _make_user(
                        jmgr_data["name"], jmgr_data["email"],
                        UserRole.MANAGER, sd_div, pos_jm, mgr_user,
                    )
                    db.add(jm_user)
                    await db.flush()

                    for st in sd_data["staff"]:
                        level = 2 if st["strata"] == 4 else 1
                        title = f"Staf Strata {st['strata']}"
                        pos_code = f"POS-S{st['strata']}-{sd_dv['code']}"
                        pos_st = _make_position(title, pos_code, level, sd_div)
                        db.add(pos_st)
                        await db.flush()

                        st_user = _make_user(
                            st["name"], st["email"],
                            UserRole.EMPLOYEE, sd_div, pos_st, jm_user,
                        )
                        db.add(st_user)
                        await db.flush()

        # ── KPI Indicators ─────────────────────────────────────────────────────
        print("\n[KPI INDICATORS]")
        for k in KPI_INDICATORS:
            kpi = KPIIndicator(
                code=k["code"],
                name=k["name"],
                description=k.get("desc"),
                category=k["category"],
                kpi_type=KPIType.QUANTITATIVE,
                unit=k["unit"],
                weight=k["weight"],
                is_active=True,
            )
            db.add(kpi)
        await db.flush()
        print(f"  {len(KPI_INDICATORS)} KPI indicators created")

        # ── Work Cards (PSN / PMN / Team Leader) ───────────────────────────────
        print("\n[WORK CARDS — PSN / PMN / Team Leader]")
        wc_count = await seed_work_cards(db)

        await db.commit()

        # ── Summary ────────────────────────────────────────────────────────────
        print("\n" + "=" * 60)
        print("  SEED BERHASIL!")
        print("=" * 60)
        print(f"\n  Total employee ID dibuat : {_emp_seq}")
        print(f"  Work cards dibuat        : {wc_count}")
        print("\n  Akun Login (password: Pindad@2026)")
        print("  " + "-" * 56)
        print(f"  {'Role':<14} {'Email':<40} {'Jabatan'}")
        print("  " + "-" * 56)
        _creds = [
            ("SUPER_ADMIN", "admin@pindad.co.id",        "System Admin"),
            ("SUPER_ADMIN", "dir.utama@pindad.co.id",    "Direktur Utama"),
            ("ADMIN",       "dir.produksi@pindad.co.id", "Direktur Produksi"),
            ("ADMIN",       "dir.keuangan@pindad.co.id", "Direktur Keuangan"),
            ("ADMIN",       "dir.sdm@pindad.co.id",      "Direktur SDM"),
            ("MANAGER",     "gm.senjata@pindad.co.id",   "GM Divisi Senjata"),
            ("MANAGER",     "vp.ti@pindad.co.id",        "VP Divisi TI"),
            ("MANAGER",     "mgr.sjt.prd@pindad.co.id",  "Manager Dept. Produksi Senjata"),
            ("MANAGER",     "jmgr.sjt.mch@pindad.co.id", "Junior Manager Sub Machining"),
            ("EMPLOYEE",    "s4.sjt.mch@pindad.co.id",   "Staf Strata 4"),
            ("EMPLOYEE",    "s5.sjt.mch@pindad.co.id",   "Staf Strata 5"),
        ]
        for role, email, jabatan in _creds:
            print(f"  {role:<14} {email:<40} {jabatan}")
        print("  " + "-" * 56)
        print("\n  Login endpoint: POST /api/v1/auth/login")
        print("  Field: username=<email>, password=Pindad@2026")
        print()
        print("  Work Cards per klasifikasi:")
        psn_wcs  = [t for t in WORK_CARD_TEMPLATES if t["project_type"] == ProjectType.PSN]
        pmn_wcs  = [t for t in WORK_CARD_TEMPLATES if t["project_type"] == ProjectType.PMN]
        tl_wcs   = [t for t in WORK_CARD_TEMPLATES if t["project_type"] == ProjectType.TEAM_LEADER]
        print(f"    PSN  (Proyek Strategis Nasional) : {len(psn_wcs)} work card")
        print(f"    PMN  (Penyertaan Modal Negara)   : {len(pmn_wcs)} work card")
        print(f"    TL   (Team Leader)               : {len(tl_wcs)} work card")
        print()


async def seed_work_cards_only() -> None:
    """Jalankan hanya seed work card (untuk re-seed parsial tanpa rebuild semua data)."""
    async with AsyncSessionLocal() as db:
        print("=" * 60)
        print("  Seeding Work Cards saja (--work-cards-only)")
        print("=" * 60)
        print("\n[WORK CARDS — PSN / PMN / Team Leader]")
        count = await seed_work_cards(db)
        await db.commit()
        print(f"\n  Total work card dibuat: {count}")
        print("  SELESAI.")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="PMP Horizon Production Seeder")
    parser.add_argument(
        "--work-cards-only",
        action="store_true",
        help="Hanya seed work card (skip users/divisions/KPI)",
    )
    args = parser.parse_args()

    if args.work_cards_only:
        asyncio.run(seed_work_cards_only())
    else:
        asyncio.run(seed())
