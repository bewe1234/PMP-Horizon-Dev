import { apiClient } from "@/lib/api-client";
import type {
  WorkCardResponse,
  WorkCardDetail,
  WorkCardCreate,
  WorkCardUpdate,
  WorkCardStatusUpdate,
  WorkCardProgressUpdate,
  CommentCreate,
  CommentResponse,
  PaginatedResponse,
  WorkCardFilters,
} from "@/types/api";

export const workCardApi = {
  list: async (filters: WorkCardFilters = {}): Promise<PaginatedResponse<WorkCardResponse>> => {
    const { data } = await apiClient.get<PaginatedResponse<WorkCardResponse>>("/work-cards", {
      params: filters,
    });
    return data;
  },

  myTasks: async (): Promise<WorkCardResponse[]> => {
    const { data } = await apiClient.get<WorkCardResponse[]>("/work-cards/my-tasks");
    return data;
  },

  get: async (id: string): Promise<WorkCardDetail> => {
    const { data } = await apiClient.get<WorkCardDetail>(`/work-cards/${id}`);
    return data;
  },

  create: async (payload: WorkCardCreate): Promise<WorkCardResponse> => {
    const { data } = await apiClient.post<WorkCardResponse>("/work-cards", payload);
    return data;
  },

  update: async (id: string, payload: WorkCardUpdate): Promise<WorkCardResponse> => {
    const { data } = await apiClient.patch<WorkCardResponse>(`/work-cards/${id}`, payload);
    return data;
  },

  changeStatus: async (id: string, payload: WorkCardStatusUpdate): Promise<WorkCardResponse> => {
    const { data } = await apiClient.post<WorkCardResponse>(`/work-cards/${id}/status`, payload);
    return data;
  },

  updateProgress: async (id: string, payload: WorkCardProgressUpdate): Promise<WorkCardResponse> => {
    const { data } = await apiClient.post<WorkCardResponse>(`/work-cards/${id}/progress`, payload);
    return data;
  },

  delete: async (id: string): Promise<void> => {
    await apiClient.delete(`/work-cards/${id}`);
  },

  listComments: async (id: string): Promise<CommentResponse[]> => {
    const { data } = await apiClient.get<CommentResponse[]>(`/work-cards/${id}/comments`);
    return data;
  },

  addComment: async (id: string, payload: CommentCreate): Promise<CommentResponse> => {
    const { data } = await apiClient.post<CommentResponse>(`/work-cards/${id}/comments`, payload);
    return data;
  },
};
