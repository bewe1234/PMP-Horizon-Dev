"use client";

import { useQuery, useMutation, useQueryClient } from "@tanstack/react-query";
import { kpiApi } from "../api/kpiApi";
import type { KPIScoreCreate } from "@/types/api";

export function useKPIIndicators(activeOnly = true) {
  return useQuery({
    queryKey: ["kpi-indicators", activeOnly],
    queryFn: () => kpiApi.listIndicators(activeOnly),
  });
}

export function useKPITargets(userId?: string, periodYear?: number) {
  return useQuery({
    queryKey: ["kpi-targets", userId, periodYear],
    queryFn: () => kpiApi.listTargets(userId, periodYear),
  });
}

export function useMyKPIDashboard(periodYear: number, periodNumber: number) {
  return useQuery({
    queryKey: ["kpi-dashboard", "me", periodYear, periodNumber],
    queryFn: () => kpiApi.myDashboard(periodYear, periodNumber),
    enabled: !!periodYear && !!periodNumber,
  });
}

export function useUserKPIDashboard(userId: string, periodYear: number, periodNumber: number) {
  return useQuery({
    queryKey: ["kpi-dashboard", userId, periodYear, periodNumber],
    queryFn: () => kpiApi.userDashboard(userId, periodYear, periodNumber),
    enabled: !!userId && !!periodYear && !!periodNumber,
  });
}

export function useSubmitScore() {
  const qc = useQueryClient();
  return useMutation({
    mutationFn: (data: KPIScoreCreate) => kpiApi.submitScore(data),
    onSuccess: () => {
      qc.invalidateQueries({ queryKey: ["kpi-dashboard"] });
    },
  });
}
