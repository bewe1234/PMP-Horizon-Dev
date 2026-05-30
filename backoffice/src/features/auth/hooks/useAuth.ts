"use client";

import { useMutation, useQuery, useQueryClient } from "@tanstack/react-query";
import { useRouter } from "next/navigation";
import { authApi } from "../api/authApi";
import { useAuthStore } from "@/store/auth.store";
import { getErrorMessage } from "@/lib/api-client";

export function useLogin() {
  const router = useRouter();
  const { setAuth } = useAuthStore();

  return useMutation({
    mutationFn: ({ email, password }: { email: string; password: string }) =>
      authApi.login(email, password),
    onSuccess: async (tokenData) => {
      // Store token first so subsequent request gets it
      if (typeof window !== "undefined") {
        localStorage.setItem("pmp_bo_token", tokenData.access_token);
      }
      // Fetch user profile
      const user = await authApi.me();
      setAuth(user, tokenData.access_token);
      router.replace("/");
    },
    onError: (err) => {
      throw new Error(getErrorMessage(err));
    },
  });
}

export function useMe() {
  const { token } = useAuthStore();
  return useQuery({
    queryKey: ["auth", "me"],
    queryFn: authApi.me,
    enabled: !!token,
    staleTime: 5 * 60 * 1000,
  });
}

export function useLogout() {
  const router = useRouter();
  const qc = useQueryClient();
  const { clearAuth } = useAuthStore();

  return () => {
    clearAuth();
    qc.clear();
    router.replace("/login");
  };
}
