// ─── Enums ────────────────────────────────────────────────────────────────────

export type UserRole = "super_admin" | "admin" | "manager" | "employee" | "viewer";
export type ApprovalStatus = "pending" | "approved" | "rejected" | "revision";
export type KPIType = "quantitative" | "qualitative";
export type KPICategory = "financial" | "customer" | "internal_process" | "learning_growth";
export type KPIPeriod = "monthly" | "quarterly" | "semester" | "annual";

// ─── Auth ─────────────────────────────────────────────────────────────────────

export interface TokenResponse {
  access_token: string;
  token_type: string;
  expires_in: number;
}

// ─── User ─────────────────────────────────────────────────────────────────────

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

// ─── Organisation ─────────────────────────────────────────────────────────────

export interface DivisionResponse {
  id: string;
  name: string;
  code: string;
  description: string | null;
  parent_id: string | null;
  created_at: string;
  updated_at: string;
}

export interface DivisionCreate {
  name: string;
  code: string;
  description?: string;
  parent_id?: string;
}

export interface DivisionUpdate {
  name?: string;
  description?: string;
  parent_id?: string;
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

export interface PositionCreate {
  title: string;
  code: string;
  level: number;
  division_id: string;
}

export interface PositionUpdate {
  title?: string;
  level?: number;
  division_id?: string;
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

export interface KPIIndicatorCreate {
  code: string;
  name: string;
  description?: string;
  category: KPICategory;
  kpi_type: KPIType;
  unit?: string;
  weight: number;
  owner_division_id?: string;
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

export interface KPITargetCreate {
  indicator_id: string;
  user_id?: string;
  division_id?: string;
  period: KPIPeriod;
  period_year: number;
  period_number: number;
  target_value: number;
  minimum_value?: number;
  stretch_value?: number;
}

// ─── RKAP ─────────────────────────────────────────────────────────────────────

export interface RKAPResponse {
  id: string;
  year: number;
  title: string;
  description: string | null;
  status: ApprovalStatus;
  total_budget: string;
  approved_at: string | null;
  approved_by: UserSummary | null;
  item_count: number;
  created_at: string;
  updated_at: string;
}

export interface RKAPCreate {
  year: number;
  title: string;
  description?: string;
  total_budget?: number;
}

export interface RKAPUpdate {
  title?: string;
  description?: string;
  total_budget?: number;
  status?: ApprovalStatus;
}

export interface RKAPItemResponse {
  id: string;
  rkap_id: string;
  division_id: string;
  activity_name: string;
  budget_planned: string;
  budget_realized: string;
  q1_target: string | null;
  q2_target: string | null;
  q3_target: string | null;
  q4_target: string | null;
  notes: string | null;
  absorption_pct: string;
  created_at: string;
  updated_at: string;
}

export interface RKAPItemCreate {
  division_id: string;
  activity_name: string;
  budget_planned: number;
  budget_realized?: number;
  q1_target?: number;
  q2_target?: number;
  q3_target?: number;
  q4_target?: number;
  notes?: string;
}

export interface RKAPItemUpdate {
  activity_name?: string;
  budget_planned?: number;
  budget_realized?: number;
  q1_target?: number;
  q2_target?: number;
  q3_target?: number;
  q4_target?: number;
  notes?: string;
}

// ─── Pagination ───────────────────────────────────────────────────────────────

export interface PaginatedResponse<T> {
  items: T[];
  total: number;
  page: number;
  size: number;
  pages: number;
}
