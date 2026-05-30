import enum


class UserRole(str, enum.Enum):
    SUPER_ADMIN = "super_admin"
    ADMIN = "admin"
    MANAGER = "manager"
    EMPLOYEE = "employee"
    VIEWER = "viewer"


class WorkCardStatus(str, enum.Enum):
    DRAFT = "draft"
    ASSIGNED = "assigned"
    IN_PROGRESS = "in_progress"
    REVIEW = "review"
    DONE = "done"
    OVERDUE = "overdue"
    CANCELLED = "cancelled"


class WorkCardPriority(str, enum.Enum):
    CRITICAL = "critical"
    HIGH = "high"
    MEDIUM = "medium"
    LOW = "low"


class KPIType(str, enum.Enum):
    QUANTITATIVE = "quantitative"   # Numerik (%, Rp, unit)
    QUALITATIVE = "qualitative"     # Skala 1-5 / deskriptif


class KPICategory(str, enum.Enum):
    FINANCIAL = "financial"
    CUSTOMER = "customer"
    INTERNAL_PROCESS = "internal_process"
    LEARNING_GROWTH = "learning_growth"


class KPIPeriod(str, enum.Enum):
    MONTHLY = "monthly"
    QUARTERLY = "quarterly"
    SEMESTER = "semester"
    ANNUAL = "annual"


class KPIScoreStatus(str, enum.Enum):
    EXCEED = "exceed"       # > 110%
    ACHIEVE = "achieve"     # 90–110%
    BELOW = "below"         # 70–89%
    CRITICAL = "critical"   # < 70%


class ApprovalStatus(str, enum.Enum):
    PENDING = "pending"
    APPROVED = "approved"
    REJECTED = "rejected"
    REVISION = "revision"


class SLAStatus(str, enum.Enum):
    ON_TRACK = "on_track"
    AT_RISK = "at_risk"       # 75–99% dari deadline
    BREACHED = "breached"     # sudah lewat deadline


class ProductLifecycleStage(str, enum.Enum):
    CONCEPT = "concept"
    DEVELOPMENT = "development"
    PROTOTYPE = "prototype"
    TESTING = "testing"
    PRODUCTION = "production"
    MAINTENANCE = "maintenance"
    EOL = "end_of_life"


class DependencyType(str, enum.Enum):
    FINISH_TO_START = "finish_to_start"     # B mulai setelah A selesai
    START_TO_START = "start_to_start"       # B mulai bersamaan A
    FINISH_TO_FINISH = "finish_to_finish"   # B selesai bersamaan A
    START_TO_FINISH = "start_to_finish"     # B selesai setelah A mulai


class ArbitrationStatus(str, enum.Enum):
    OPEN = "open"
    IN_REVIEW = "in_review"
    RESOLVED = "resolved"
    ESCALATED = "escalated"


class ProjectType(str, enum.Enum):
    """
    Klasifikasi proyek PT Pindad sesuai sumber pendanaan / kepemimpinan.

    PSN  — Proyek Strategis Nasional
           Proyek yang ditetapkan pemerintah sebagai prioritas nasional
           (Perpres, RPJMN). Memerlukan pelaporan khusus ke Kementerian BUMN.

    PMN  — Penyertaan Modal Negara
           Proyek yang didanai dari PMN (injeksi modal pemerintah ke BUMN).
           Memerlukan laporan penyerapan anggaran ke DPR/Kementerian.

    TEAM_LEADER — Proyek dipimpin Team Leader
           Proyek internal yang dipimpin langsung oleh Team Leader
           tanpa kewajiban pelaporan eksternal khusus.
    """
    PSN = "psn"
    PMN = "pmn"
    TEAM_LEADER = "team_leader"
