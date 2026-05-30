"use client";

import { useMutation, useQuery, useQueryClient } from "@tanstack/react-query";
import { rkapApi } from "../api/rkapApi";
import type { RKAPCreate, RKAPUpdate, RKAPItemCreate, RKAPItemUpdate } from "@/types/api";

export function useRkapList(page = 1, size = 20) {
  return useQuery({
    queryKey: ["rkap", page, size],
    queryFn: () => rkapApi.list(page, size),
  });
}

export function useRkap(id: string) {
  return useQuery({
    queryKey: ["rkap", id],
    queryFn: () => rkapApi.get(id),
    enabled: !!id,
  });
}

export function useCreateRkap() {
  const qc = useQueryClient();
  return useMutation({
    mutationFn: (body: RKAPCreate) => rkapApi.create(body),
    onSuccess: () => qc.invalidateQueries({ queryKey: ["rkap"] }),
  });
}

export function useUpdateRkap() {
  const qc = useQueryClient();
  return useMutation({
    mutationFn: ({ id, body }: { id: string; body: RKAPUpdate }) => rkapApi.update(id, body),
    onSuccess: () => qc.invalidateQueries({ queryKey: ["rkap"] }),
  });
}

export function useDeleteRkap() {
  const qc = useQueryClient();
  return useMutation({
    mutationFn: (id: string) => rkapApi.delete(id),
    onSuccess: () => qc.invalidateQueries({ queryKey: ["rkap"] }),
  });
}

export function useRkapItems(rkapId: string) {
  return useQuery({
    queryKey: ["rkap-items", rkapId],
    queryFn: () => rkapApi.listItems(rkapId),
    enabled: !!rkapId,
  });
}

export function useCreateRkapItem() {
  const qc = useQueryClient();
  return useMutation({
    mutationFn: ({ rkapId, body }: { rkapId: string; body: RKAPItemCreate }) =>
      rkapApi.createItem(rkapId, body),
    onSuccess: (_data, vars) => {
      qc.invalidateQueries({ queryKey: ["rkap-items", vars.rkapId] });
      qc.invalidateQueries({ queryKey: ["rkap"] });
    },
  });
}

export function useUpdateRkapItem() {
  const qc = useQueryClient();
  return useMutation({
    mutationFn: ({
      rkapId,
      itemId,
      body,
    }: {
      rkapId: string;
      itemId: string;
      body: RKAPItemUpdate;
    }) => rkapApi.updateItem(rkapId, itemId, body),
    onSuccess: (_data, vars) => {
      qc.invalidateQueries({ queryKey: ["rkap-items", vars.rkapId] });
      qc.invalidateQueries({ queryKey: ["rkap"] });
    },
  });
}

export function useDeleteRkapItem() {
  const qc = useQueryClient();
  return useMutation({
    mutationFn: ({ rkapId, itemId }: { rkapId: string; itemId: string }) =>
      rkapApi.deleteItem(rkapId, itemId),
    onSuccess: (_data, vars) => {
      qc.invalidateQueries({ queryKey: ["rkap-items", vars.rkapId] });
      qc.invalidateQueries({ queryKey: ["rkap"] });
    },
  });
}
