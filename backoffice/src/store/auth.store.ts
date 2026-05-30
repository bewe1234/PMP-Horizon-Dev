"use client";

import { create } from "zustand";
import { persist } from "zustand/middleware";
import type { UserResponse } from "@/types/api";

interface AuthState {
  user: UserResponse | null;
  token: string | null;
  setAuth: (user: UserResponse, token: string) => void;
  clearAuth: () => void;
  isAuthenticated: () => boolean;
}

export const useAuthStore = create<AuthState>()(
  persist(
    (set, get) => ({
      user: null,
      token: null,

      setAuth: (user, token) => {
        if (typeof window !== "undefined") {
          localStorage.setItem("pmp_bo_token", token);
        }
        set({ user, token });
      },

      clearAuth: () => {
        if (typeof window !== "undefined") {
          localStorage.removeItem("pmp_bo_token");
        }
        set({ user: null, token: null });
      },

      isAuthenticated: () => !!get().token,
    }),
    {
      name: "pmp-backoffice-auth",
      partialize: (state) => ({ user: state.user, token: state.token }),
    }
  )
);
