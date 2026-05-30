"use client";

import { useMutation, useQuery, useQueryClient } from "@tanstack/react-query";
import { orgApi } from "../api/orgApi";
import type { DivisionCreate, DivisionUpdate, PositionCreate, PositionUpdate } from "@/types/api";

// ── Division hooks ────────────────────────────────────────────────────────────

export function useDivisions(page = 1, size = 50) {
  return useQuery({
    queryKey: ["divisions", page, size],
    queryFn: () => orgApi.listDivisions(page, size),
  });
}

export function useCreateDivision() {
  const qc = useQueryClient();
  return useMutation({
    mutationFn: (body: DivisionCreate) => orgApi.createDivision(body),
    onSuccess: () => qc.invalidateQueries({ queryKey: ["divisions"] }),
  });
}

export function useUpdateDivision() {
  const qc = useQueryClient();
  return useMutation({
    mutationFn: ({ id, body }: { id: string; body: DivisionUpdate }) =>
      orgApi.updateDivision(id, body),
    onSuccess: () => qc.invalidateQueries({ queryKey: ["divisions"] }),
  });
}

export function useDeleteDivision() {
  const qc = useQueryClient();
  return useMutation({
    mutationFn: (id: string) => orgApi.deleteDivision(id),
    onSuccess: () => {
      qc.invalidateQueries({ queryKey: ["divisions"] });
      qc.invalidateQueries({ queryKey: ["positions"] });
    },
  });
}

// ── Position hooks ────────────────────────────────────────────────────────────

export function usePositions(page = 1, size = 50) {
  return useQuery({
    queryKey: ["positions", page, size],
    queryFn: () => orgApi.listPositions(page, size),
  });
}

export function useCreatePosition() {
  const qc = useQueryClient();
  return useMutation({
    mutationFn: (body: PositionCreate) => orgApi.createPosition(body),
    onSuccess: () => qc.invalidateQueries({ queryKey: ["positions"] }),
  });
}

export function useUpdatePosition() {
  const qc = useQueryClient();
  return useMutation({
    mutationFn: ({ id, body }: { id: string; body: PositionUpdate }) =>
      orgApi.updatePosition(id, body),
    onSuccess: () => qc.invalidateQueries({ queryKey: ["positions"] }),
  });
}

export function useDeletePosition() {
  const qc = useQueryClient();
  return useMutation({
    mutationFn: (id: string) => orgApi.deletePosition(id),
    onSuccess: () => qc.invalidateQueries({ queryKey: ["positions"] }),
  });
}
