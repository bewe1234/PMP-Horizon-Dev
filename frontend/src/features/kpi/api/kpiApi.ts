import { apiClient } from "@/lib/api-client";
import type {
  KPIIndicatorResponse,
  KPITargetResponse,
  KPIScoreCreate,
  KPIScoreResponse,
  KPIDashboard,
} from "@/types/api";

export const kpiApi = {
  listIndicators: async (activeOnly = true): Promise<KPIIndicatorResponse[]> => {
    const { data } = await apiClient.get<KPIIndicatorResponse[]>("/kpi/indicators", {
      params: { active_only: activeOnly },
    });
    return data;
  },

  listTargets: async (userId?: string, periodYear?: number): Promise<KPITargetResponse[]> => {
    const { data } = await apiClient.get<KPITargetResponse[]>("/kpi/targets", {
      params: { user_id: userId, period_year: periodYear },
    });
    return data;
  },

  submitScore: async (payload: KPIScoreCreate): Promise<KPIScoreResponse> => {
    const { data } = await apiClient.post<KPIScoreResponse>("/kpi/scores", payload);
    return data;
  },

  myDashboard: async (periodYear: number, periodNumber: number): Promise<KPIDashboard> => {
    const { data } = await apiClient.get<KPIDashboard>("/kpi/dashboard/me/summary", {
      params: { period_year: periodYear, period_number: periodNumber },
    });
    return data;
  },

  userDashboard: async (
    userId: string,
    periodYear: number,
    periodNumber: number
  ): Promise<KPIDashboard> => {
    const { data } = await apiClient.get<KPIDashboard>(`/kpi/dashboard/${userId}`, {
      params: { period_year: periodYear, period_number: periodNumber },
    });
    return data;
  },
};
