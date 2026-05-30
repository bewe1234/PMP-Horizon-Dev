"use client";

import { useState } from "react";
import { useForm } from "react-hook-form";
import { zodResolver } from "@hookform/resolvers/zod";
import { z } from "zod";
import { Zap, Eye, EyeOff, Loader2 } from "lucide-react";
import { Button } from "@/components/ui/button";
import { Input } from "@/components/ui/input";
import { Label } from "@/components/ui/label";
import { useLogin } from "../hooks/useAuth";
import { getErrorMessage } from "@/lib/api-client";

const schema = z.object({
  email: z.string().email("Format email tidak valid"),
  password: z.string().min(1, "Password wajib diisi"),
});
type FormData = z.infer<typeof schema>;

export default function LoginForm() {
  const [showPw, setShowPw] = useState(false);
  const [serverError, setServerError] = useState<string | null>(null);
  const login = useLogin();

  const {
    register,
    handleSubmit,
    formState: { errors, isSubmitting },
  } = useForm<FormData>({ resolver: zodResolver(schema) });

  const onSubmit = async (values: FormData) => {
    setServerError(null);
    try {
      await login.mutateAsync({ email: values.email, password: values.password });
    } catch (err) {
      setServerError(getErrorMessage(err));
    }
  };

  return (
    <div className="w-full max-w-sm">
      {/* Card */}
      <div className="rounded-xl border border-border bg-card p-8 shadow-2xl">
        {/* Header */}
        <div className="flex flex-col items-center gap-3 mb-8">
          <div className="flex items-center justify-center w-10 h-10 rounded-xl bg-primary">
            <Zap size={18} className="text-primary-foreground" />
          </div>
          <div className="text-center">
            <h1 className="text-xl font-bold text-foreground">PMP Horizon</h1>
            <p className="text-xs text-muted-foreground mt-1">Admin Panel — PT Pindad</p>
          </div>
        </div>

        {/* Form */}
        <form onSubmit={handleSubmit(onSubmit)} className="space-y-4">
          <div className="space-y-1.5">
            <Label htmlFor="email" className="text-xs">
              Email
            </Label>
            <Input
              id="email"
              type="email"
              placeholder="admin@pindad.co.id"
              autoComplete="email"
              {...register("email")}
              className="h-9 text-sm"
            />
            {errors.email && (
              <p className="text-xs text-destructive">{errors.email.message}</p>
            )}
          </div>

          <div className="space-y-1.5">
            <Label htmlFor="password" className="text-xs">
              Password
            </Label>
            <div className="relative">
              <Input
                id="password"
                type={showPw ? "text" : "password"}
                placeholder="••••••••"
                autoComplete="current-password"
                {...register("password")}
                className="h-9 text-sm pr-9"
              />
              <button
                type="button"
                onClick={() => setShowPw((p) => !p)}
                className="absolute right-2.5 top-1/2 -translate-y-1/2 text-muted-foreground hover:text-foreground"
              >
                {showPw ? <EyeOff size={14} /> : <Eye size={14} />}
              </button>
            </div>
            {errors.password && (
              <p className="text-xs text-destructive">{errors.password.message}</p>
            )}
          </div>

          {serverError && (
            <div className="rounded-md bg-destructive/15 border border-destructive/30 px-3 py-2 text-xs text-destructive">
              {serverError}
            </div>
          )}

          <Button
            type="submit"
            className="w-full h-9 text-sm font-semibold"
            disabled={isSubmitting || login.isPending}
          >
            {(isSubmitting || login.isPending) && (
              <Loader2 size={14} className="mr-2 animate-spin" />
            )}
            Masuk ke Sistem
          </Button>
        </form>
      </div>
      <p className="text-center text-xs text-muted-foreground mt-4">
        Hubungi Admin jika tidak bisa login · Ext. 1234
      </p>
    </div>
  );
}
