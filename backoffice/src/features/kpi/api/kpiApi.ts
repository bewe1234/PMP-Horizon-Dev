import { apiClient } from "@/lib/api-client";
import type {
  KPIIndicatorResponse,
  KPIIndicatorCreate,
  KPITargetResponse,
  KPITargetCreate,
  PaginatedResponse,
} from "@/types/api";

export const kpiApi = {
  // ── Indicators ────────────────────────────────────────────────────────────
  listIndicators: async (page = 1, size = 50): Promise<PaginatedResponse<KPIIndicatorResponse>> => {
    const { data } = await apiClient.get("/kpi/indicators", { params: { page, size } });
    return data;
  },

  createIndicator: async (body: KPIIndicatorCreate): Promise<KPIIndicatorResponse> => {
    const { data } = await apiClient.post("/kpi/indicators", body);
    return data;
  },

  updateIndicator: async (
    id: string,
    body: Partial<KPIIndicatorCreate>
  ): Promise<KPIIndicatorResponse> => {
    const { data } = await apiClient.patch(`/kpi/indicators/${id}`, body);
    return data;
  },

  deleteIndicator: async (id: string): Promise<void> => {
    await apiClient.delete(`/kpi/indicators/${id}`);
  },

  // ── Targets ───────────────────────────────────────────────────────────────
  listTargets: async (
    page = 1,
    size = 50,
    filters?: { indicator_id?: string; year?: number }
  ): Promise<PaginatedResponse<KPITargetResponse>> => {
    const { data } = await apiClient.get("/kpi/targets", {
      params: { page, size, ...filters },
    });
    return data;
  },

  createTarget: async (body: KPITargetCreate): Promise<KPITargetResponse> => {
    const { data } = await apiClient.post("/kpi/targets", body);
    return data;
  },

  updateTarget: async (
    id: string,
    body: Partial<KPITargetCreate>
  ): Promise<KPITargetResponse> => {
    const { data } = await apiClient.patch(`/kpi/targets/${id}`, body);
    return data;
  },

  deleteTarget: async (id: string): Promise<void> => {
    await apiClient.delete(`/kpi/targets/${id}`);
  },
};
