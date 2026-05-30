import { apiClient } from "@/lib/api-client";
import type { UserResponse, UserCreate, UserUpdate, PaginatedResponse } from "@/types/api";

export const usersApi = {
  list: async (page = 1, size = 20): Promise<PaginatedResponse<UserResponse>> => {
    const { data } = await apiClient.get("/users", { params: { page, size } });
    return data;
  },

  get: async (id: string): Promise<UserResponse> => {
    const { data } = await apiClient.get(`/users/${id}`);
    return data;
  },

  create: async (body: UserCreate): Promise<UserResponse> => {
    const { data } = await apiClient.post("/users", body);
    return data;
  },

  update: async (id: string, body: UserUpdate): Promise<UserResponse> => {
    const { data } = await apiClient.patch(`/users/${id}`, body);
    return data;
  },

  deactivate: async (id: string): Promise<UserResponse> => {
    const { data } = await apiClient.patch(`/users/${id}`, { is_active: false });
    return data;
  },

  activate: async (id: string): Promise<UserResponse> => {
    const { data } = await apiClient.patch(`/users/${id}`, { is_active: true });
    return data;
  },

  resetPassword: async (id: string, newPassword: string): Promise<void> => {
    await apiClient.post(`/users/${id}/reset-password`, { new_password: newPassword });
  },
};
