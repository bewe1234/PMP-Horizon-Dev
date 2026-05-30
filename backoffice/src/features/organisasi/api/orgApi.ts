import { apiClient } from "@/lib/api-client";
import type {
  DivisionResponse,
  DivisionCreate,
  DivisionUpdate,
  PositionResponse,
  PositionCreate,
  PositionUpdate,
  PaginatedResponse,
} from "@/types/api";

export const orgApi = {
  // ── Divisions ──────────────────────────────────────────────────────────────
  listDivisions: async (page = 1, size = 50): Promise<PaginatedResponse<DivisionResponse>> => {
    const { data } = await apiClient.get("/divisions", { params: { page, size } });
    return data;
  },

  getDivision: async (id: string): Promise<DivisionResponse> => {
    const { data } = await apiClient.get(`/divisions/${id}`);
    return data;
  },

  createDivision: async (body: DivisionCreate): Promise<DivisionResponse> => {
    const { data } = await apiClient.post("/divisions", body);
    return data;
  },

  updateDivision: async (id: string, body: DivisionUpdate): Promise<DivisionResponse> => {
    const { data } = await apiClient.patch(`/divisions/${id}`, body);
    return data;
  },

  deleteDivision: async (id: string): Promise<void> => {
    await apiClient.delete(`/divisions/${id}`);
  },

  // ── Positions ──────────────────────────────────────────────────────────────
  listPositions: async (page = 1, size = 50): Promise<PaginatedResponse<PositionResponse>> => {
    const { data } = await apiClient.get("/positions", { params: { page, size } });
    return data;
  },

  createPosition: async (body: PositionCreate): Promise<PositionResponse> => {
    const { data } = await apiClient.post("/positions", body);
    return data;
  },

  updatePosition: async (id: string, body: PositionUpdate): Promise<PositionResponse> => {
    const { data } = await apiClient.patch(`/positions/${id}`, body);
    return data;
  },

  deletePosition: async (id: string): Promise<void> => {
    await apiClient.delete(`/positions/${id}`);
  },
};
