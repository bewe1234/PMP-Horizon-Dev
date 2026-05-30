import { apiClient } from "@/lib/api-client";
import type { TokenResponse, UserResponse, PasswordChangeRequest } from "@/types/api";

export const authApi = {
  login: async (username: string, password: string): Promise<TokenResponse> => {
    const form = new URLSearchParams({ username, password });
    const { data } = await apiClient.post<TokenResponse>("/auth/login", form, {
      headers: { "Content-Type": "application/x-www-form-urlencoded" },
    });
    return data;
  },

  me: async (): Promise<UserResponse> => {
    const { data } = await apiClient.get<UserResponse>("/auth/me");
    return data;
  },

  changePassword: async (payload: PasswordChangeRequest): Promise<void> => {
    await apiClient.post("/auth/change-password", payload);
  },
};
