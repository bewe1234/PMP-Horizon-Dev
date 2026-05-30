import { apiClient } from "@/lib/api-client";
import type {
  RKAPResponse,
  RKAPCreate,
  RKAPUpdate,
  RKAPItemResponse,
  RKAPItemCreate,
  RKAPItemUpdate,
  PaginatedResponse,
} from "@/types/api";

export const rkapApi = {
  // ── RKAP ──────────────────────────────────────────────────────────────────
  list: async (page = 1, size = 20): Promise<PaginatedResponse<RKAPResponse>> => {
    const { data } = await apiClient.get("/rkap", { params: { page, size } });
    return data;
  },

  get: async (id: string): Promise<RKAPResponse> => {
    const { data } = await apiClient.get(`/rkap/${id}`);
    return data;
  },

  create: async (body: RKAPCreate): Promise<RKAPResponse> => {
    const { data } = await apiClient.post("/rkap", body);
    return data;
  },

  update: async (id: string, body: RKAPUpdate): Promise<RKAPResponse> => {
    const { data } = await apiClient.patch(`/rkap/${id}`, body);
    return data;
  },

  delete: async (id: string): Promise<void> => {
    await apiClient.delete(`/rkap/${id}`);
  },

  // ── RKAP Items ────────────────────────────────────────────────────────────
  listItems: async (rkapId: string): Promise<PaginatedResponse<RKAPItemResponse>> => {
    const { data } = await apiClient.get(`/rkap/${rkapId}/items`, {
      params: { page: 1, size: 200 },
    });
    return data;
  },

  createItem: async (rkapId: string, body: RKAPItemCreate): Promise<RKAPItemResponse> => {
    const { data } = await apiClient.post(`/rkap/${rkapId}/items`, body);
    return data;
  },

  updateItem: async (
    rkapId: string,
    itemId: string,
    body: RKAPItemUpdate
  ): Promise<RKAPItemResponse> => {
    const { data } = await apiClient.patch(`/rkap/${rkapId}/items/${itemId}`, body);
    return data;
  },

  deleteItem: async (rkapId: string, itemId: string): Promise<void> => {
    await apiClient.delete(`/rkap/${rkapId}/items/${itemId}`);
  },
};
