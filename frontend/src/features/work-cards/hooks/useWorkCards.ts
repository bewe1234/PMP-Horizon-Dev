"use client";

import { useQuery, useMutation, useQueryClient } from "@tanstack/react-query";
import { workCardApi } from "../api/workCardApi";
import type { WorkCardCreate, WorkCardUpdate, WorkCardStatusUpdate, WorkCardProgressUpdate, WorkCardFilters, CommentCreate } from "@/types/api";

export const WORK_CARDS_KEY = "work-cards";

export function useWorkCards(filters: WorkCardFilters = {}) {
  return useQuery({
    queryKey: [WORK_CARDS_KEY, filters],
    queryFn: () => workCardApi.list(filters),
  });
}

export function useMyTasks() {
  return useQuery({
    queryKey: [WORK_CARDS_KEY, "my-tasks"],
    queryFn: () => workCardApi.myTasks(),
  });
}

export function useWorkCard(id: string) {
  return useQuery({
    queryKey: [WORK_CARDS_KEY, id],
    queryFn: () => workCardApi.get(id),
    enabled: !!id,
  });
}

export function useCreateWorkCard() {
  const qc = useQueryClient();
  return useMutation({
    mutationFn: (data: WorkCardCreate) => workCardApi.create(data),
    onSuccess: () => {
      qc.invalidateQueries({ queryKey: [WORK_CARDS_KEY] });
    },
  });
}

export function useUpdateWorkCard(id: string) {
  const qc = useQueryClient();
  return useMutation({
    mutationFn: (data: WorkCardUpdate) => workCardApi.update(id, data),
    onSuccess: () => {
      qc.invalidateQueries({ queryKey: [WORK_CARDS_KEY] });
    },
  });
}

export function useChangeStatus(id: string) {
  const qc = useQueryClient();
  return useMutation({
    mutationFn: (data: WorkCardStatusUpdate) => workCardApi.changeStatus(id, data),
    onSuccess: () => {
      qc.invalidateQueries({ queryKey: [WORK_CARDS_KEY] });
    },
  });
}

export function useUpdateProgress(id: string) {
  const qc = useQueryClient();
  return useMutation({
    mutationFn: (data: WorkCardProgressUpdate) => workCardApi.updateProgress(id, data),
    onSuccess: () => {
      qc.invalidateQueries({ queryKey: [WORK_CARDS_KEY, id] });
    },
  });
}

export function useDeleteWorkCard() {
  const qc = useQueryClient();
  return useMutation({
    mutationFn: (id: string) => workCardApi.delete(id),
    onSuccess: () => {
      qc.invalidateQueries({ queryKey: [WORK_CARDS_KEY] });
    },
  });
}

export function useWorkCardComments(id: string) {
  return useQuery({
    queryKey: [WORK_CARDS_KEY, id, "comments"],
    queryFn: () => workCardApi.listComments(id),
    enabled: !!id,
  });
}

export function useAddComment(workCardId: string) {
  const qc = useQueryClient();
  return useMutation({
    mutationFn: (data: CommentCreate) => workCardApi.addComment(workCardId, data),
    onSuccess: () => {
      qc.invalidateQueries({ queryKey: [WORK_CARDS_KEY, workCardId, "comments"] });
    },
  });
}
