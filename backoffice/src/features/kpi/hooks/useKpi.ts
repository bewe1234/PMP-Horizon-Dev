"use client";

import { useMutation, useQuery, useQueryClient } from "@tanstack/react-query";
import { kpiApi } from "../api/kpiApi";
import type { KPIIndicatorCreate, KPITargetCreate } from "@/types/api";

export function useKpiIndicators(page = 1, size = 50) {
  return useQuery({
    queryKey: ["kpi-indicators", page, size],
    queryFn: () => kpiApi.listIndicators(page, size),
  });
}

export function useCreateIndicator() {
  const qc = useQueryClient();
  return useMutation({
    mutationFn: (body: KPIIndicatorCreate) => kpiApi.createIndicator(body),
    onSuccess: () => qc.invalidateQueries({ queryKey: ["kpi-indicators"] }),
  });
}

export function useUpdateIndicator() {
  const qc = useQueryClient();
  return useMutation({
    mutationFn: ({ id, body }: { id: string; body: Partial<KPIIndicatorCreate> }) =>
      kpiApi.updateIndicator(id, body),
    onSuccess: () => qc.invalidateQueries({ queryKey: ["kpi-indicators"] }),
  });
}

export function useDeleteIndicator() {
  const qc = useQueryClient();
  return useMutation({
    mutationFn: (id: string) => kpiApi.deleteIndicator(id),
    onSuccess: () => {
      qc.invalidateQueries({ queryKey: ["kpi-indicators"] });
      qc.invalidateQueries({ queryKey: ["kpi-targets"] });
    },
  });
}

export function useKpiTargets(
  page = 1,
  size = 50,
  filters?: { indicator_id?: string; year?: number }
) {
  return useQuery({
    queryKey: ["kpi-targets", page, size, filters],
    queryFn: () => kpiApi.listTargets(page, size, filters),
  });
}

export function useCreateTarget() {
  const qc = useQueryClient();
  return useMutation({
    mutationFn: (body: KPITargetCreate) => kpiApi.createTarget(body),
    onSuccess: () => qc.invalidateQueries({ queryKey: ["kpi-targets"] }),
  });
}

export function useUpdateTarget() {
  const qc = useQueryClient();
  return useMutation({
    mutationFn: ({ id, body }: { id: string; body: Partial<KPITargetCreate> }) =>
      kpiApi.updateTarget(id, body),
    onSuccess: () => qc.invalidateQueries({ queryKey: ["kpi-targets"] }),
  });
}

export function useDeleteTarget() {
  const qc = useQueryClient();
  return useMutation({
    mutationFn: (id: string) => kpiApi.deleteTarget(id),
    onSuccess: () => qc.invalidateQueries({ queryKey: ["kpi-targets"] }),
  });
}
