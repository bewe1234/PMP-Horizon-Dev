import type { UserRole, KPICategory, KPIType, KPIPeriod, ApprovalStatus } from "@/types/api";

export const ROLE_LABELS: Record<UserRole, string> = {
  super_admin: "Super Admin",
  admin: "Admin",
  manager: "Manager",
  employee: "Karyawan",
  viewer: "Viewer",
};

export const ROLE_OPTIONS = Object.entries(ROLE_LABELS).map(([value, label]) => ({
  value,
  label,
})) as { value: UserRole; label: string }[];

export const KPI_CATEGORY_LABELS: Record<KPICategory, string> = {
  financial: "Keuangan",
  customer: "Pelanggan",
  internal_process: "Proses Internal",
  learning_growth: "Pembelajaran & Pertumbuhan",
};

export const KPI_TYPE_LABELS: Record<KPIType, string> = {
  quantitative: "Kuantitatif",
  qualitative: "Kualitatif",
};

export const KPI_PERIOD_LABELS: Record<KPIPeriod, string> = {
  monthly: "Bulanan",
  quarterly: "Kuartalan",
  semester: "Semester",
  annual: "Tahunan",
};

export const APPROVAL_STATUS_LABELS: Record<ApprovalStatus, string> = {
  pending: "Menunggu",
  approved: "Disetujui",
  rejected: "Ditolak",
  revision: "Revisi",
};

export const APPROVAL_STATUS_VARIANTS: Record<
  ApprovalStatus,
  "default" | "success" | "destructive" | "warning" | "outline" | "secondary"
> = {
  pending: "warning",
  approved: "success",
  rejected: "destructive",
  revision: "outline",
};
