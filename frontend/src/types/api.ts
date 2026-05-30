// ─── Enums (mirror dari backend app/models/enums.py) ─────────────────────────

export type UserRole = "super_admin" | "admin" | "manager" | "employee" | "viewer";

export type WorkCardStatus =
  | "draft"
  | "assigned"
  | "in_progress"
  | "review"
  | "done"
  | "overdue"
  | "cancelled";

export type WorkCardPriority = "critical" | "high" | "medium" | "low";

export type SLAStatus = "on_track" | "at_risk" | "breached";

export type ApprovalStatus = "pending" | "approved" | "rejected" | "revision";

export type KPIType = "quantitative" | "qualitative";

export type KPICategory =
  | "financial"
  | "customer"
  | "internal_process"
  | "learning_growth";

export type KPIPeriod = "monthly" | "quarterly" | "semester" | "annual";

export type KPIScoreStatus = "exceed" | "achieve" | "below" | "critical";

// ─── Auth ─────────────────────────────────────────────────────────────────────

export interface TokenResponse {
  access_token: string;
  token_type: string;
  expires_in: number;
}

export interface PasswordChangeRequest {
  current_password: string;
  new_password: string;
}

// ─── User ────────────────────────────────────────────────────────────────────

export interface UserSummary {
  id: string;
  employee_id: string;
  full_name: string;
  email: string;
}

export interface UserResponse {
  id: string;
  employee_id: string;
  full_name: string;
  email: string;
  role: UserRole;
  phone: string | null;
  division_id: string | null;
  position_id: string | null;
  manager_id: string | null;
  is_active: boolean;
  avatar_url: string | null;
  created_at: string;
  updated_at: string;
}

export interface UserCreate {
  employee_id: string;
  full_name: string;
  email: string;
  password: string;
  role: UserRole;
  phone?: string;
  division_id?: string;
  position_id?: string;
  manager_id?: string;
}

export interface UserUpdate {
  full_name?: string;
  email?: string;
  role?: UserRole;
  phone?: string;
  division_id?: string;
  position_id?: string;
  manager_id?: string;
  is_active?: boolean;
}

// ─── Division & Position ─────────────────────────────────────────────────────

export interface DivisionResponse {
  id: string;
  name: string;
  code: string;
  description: string | null;
  parent_id: string | null;
  created_at: string;
  updated_at: string;
}

export interface PositionResponse {
  id: string;
  title: string;
  code: string;
  level: number;
  division_id: string;
  created_at: string;
  updated_at: string;
}

// ─── Work Cards ───────────────────────────────────────────────────────────────

export interface WorkCardResponse {
  id: string;
  card_number: string;
  title: string;
  description: string | null;
  priority: WorkCardPriority;
  status: WorkCardStatus;
  sla_status: SLAStatus;
  sla_escalation_level: number;
  progress_pct: number;
  approval_status: ApprovalStatus;
  planned_start: string;
  planned_end: string;
  actual_start: string | null;
  actual_end: string | null;
  output_url: string | null;
  output_description: string | null;
  kpi_indicator_id: string | null;
  kpi_contribution_weight: string | null;
  assignee_id: string | null;
  assignee: UserSummary | null;
  parent_id: string | null;
  created_by_id: string;
  created_at: string;
  updated_at: string;
}

export interface WorkCardDetail extends WorkCardResponse {
  sub_tasks: WorkCardResponse[];
  comment_count: number;
}

export interface WorkCardCreate {
  title: string;
  description?: string;
  priority?: WorkCardPriority;
  planned_start: string;
  planned_end: string;
  kpi_indicator_id?: string;
  kpi_contribution_weight?: number;
  assignee_id?: string;
  parent_id?: string;
  output_description?: string;
}

export interface WorkCardUpdate {
  title?: string;
  description?: string;
  priority?: WorkCardPriority;
  planned_start?: string;
  planned_end?: string;
  actual_start?: string;
  actual_end?: string;
  progress_pct?: number;
  assignee_id?: string;
  output_description?: string;
  output_url?: string;
}

export interface WorkCardStatusUpdate {
  status: WorkCardStatus;
  notes?: string;
}

export interface WorkCardProgressUpdate {
  progress_pct: number;
  notes?: string;
}

export interface CommentCreate {
  content: string;
  parent_comment_id?: string;
}

export interface CommentResponse {
  id: string;
  work_card_id: string;
  author_id: string;
  content: string;
  parent_comment_id: string | null;
  created_at: string;
  updated_at: string;
}

// ─── KPI ──────────────────────────────────────────────────────────────────────

export interface KPIIndicatorResponse {
  id: string;
  code: string;
  name: string;
  description: string | null;
  category: KPICategory;
  kpi_type: KPIType;
  unit: string | null;
  weight: string;
  owner_division_id: string | null;
  is_active: boolean;
  created_at: string;
  updated_at: string;
}

export interface KPITargetResponse {
  id: string;
  indicator_id: string;
  user_id: string | null;
  division_id: string | null;
  period: KPIPeriod;
  period_year: number;
  period_number: number;
  target_value: string;
  minimum_value: string | null;
  stretch_value: string | null;
  created_at: string;
  updated_at: string;
}

export interface KPIScoreResponse {
  id: string;
  indicator_id: string;
  target_id: string;
  user_id: string;
  actual_value: string;
  achievement_pct: string;
  weighted_score: string;
  status: KPIScoreStatus;
  evidence_url: string | null;
  notes: string | null;
  scored_date: string;
  created_at: string;
  updated_at: string;
}

export interface KPIDashboard {
  user_id: string;
  period_year: number;
  period_number: number;
  period: KPIPeriod;
  total_indicators: number;
  exceed_count: number;
  achieve_count: number;
  below_count: number;
  critical_count: number;
  overall_score: string;
  scores: KPIScoreResponse[];
}

export interface KPIScoreCreate {
  indicator_id: string;
  target_id: string;
  user_id: string;
  actual_value: number;
  evidence_url?: string;
  notes?: string;
  scored_date: string;
}

// ─── Pagination ───────────────────────────────────────────────────────────────

export interface PaginatedResponse<T> {
  items: T[];
  total: number;
  page: number;
  size: number;
  pages: number;
}

// ─── Filters ──────────────────────────────────────────────────────────────────

export interface WorkCardFilters {
  page?: number;
  size?: number;
  assignee_id?: string;
  status?: WorkCardStatus;
  priority?: WorkCardPriority;
}

export interface UserFilters {
  page?: number;
  size?: number;
  division_id?: string;
  role?: UserRole;
}
