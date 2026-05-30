import { Building2, ShieldCheck } from "lucide-react";
import { LoginForm } from "@/features/auth/components/LoginForm";
import type { Metadata } from "next";

export const metadata: Metadata = {
  title: "Login — PMP Horizon",
  description: "Masuk ke sistem PMP Horizon PT Pindad",
};

export default function LoginPage() {
  return (
    <div className="min-h-screen flex">
      {/* Left panel — branding */}
      <div className="hidden lg:flex lg:w-1/2 bg-sidebar flex-col justify-between p-12">
        <div className="flex items-center gap-3">
          <div className="flex h-10 w-10 items-center justify-center rounded-xl bg-primary">
            <Building2 className="h-5 w-5 text-white" />
          </div>
          <div>
            <p className="text-lg font-bold text-white">PMP Horizon</p>
            <p className="text-xs text-slate-500">PT Pindad</p>
          </div>
        </div>

        <div className="space-y-6">
          <h2 className="text-4xl font-bold text-white leading-tight">
            Platform Manajemen
            <br />
            Performa &amp; Eksekusi
            <br />
            Operasional
          </h2>
          <p className="text-slate-400 text-sm leading-relaxed max-w-sm">
            Kelola work card, pantau KPI, dan optimalkan performa tim dengan PMP Horizon — sistem terintegrasi untuk PT Pindad.
          </p>

          <div className="grid grid-cols-2 gap-4 pt-2">
            {[
              { label: "Work Cards", desc: "Task tracking berbasis SLA" },
              { label: "KPI Management", desc: "Monitor performa individu" },
              { label: "Approval Flow", desc: "Multi-level approval" },
              { label: "Analytics", desc: "Laporan & insight" },
            ].map((item) => (
              <div key={item.label} className="rounded-xl bg-white/5 p-4">
                <p className="text-sm font-semibold text-white">{item.label}</p>
                <p className="text-xs text-slate-500 mt-0.5">{item.desc}</p>
              </div>
            ))}
          </div>
        </div>

        <div className="flex items-center gap-2 text-xs text-slate-600">
          <ShieldCheck className="h-4 w-4" />
          Sistem dilindungi enkripsi JWT &amp; audit trail
        </div>
      </div>

      {/* Right panel — form */}
      <div className="flex-1 flex items-center justify-center p-8 bg-background">
        <div className="w-full max-w-sm space-y-8">
          <div className="lg:hidden flex items-center gap-3 mb-8">
            <div className="flex h-9 w-9 items-center justify-center rounded-lg bg-primary">
              <Building2 className="h-4 w-4 text-white" />
            </div>
            <p className="text-lg font-bold">PMP Horizon</p>
          </div>

          <div>
            <h1 className="text-2xl font-bold">Selamat Datang</h1>
            <p className="text-sm text-muted-foreground mt-1.5">
              Masuk dengan akun yang diberikan oleh admin sistem
            </p>
          </div>

          <LoginForm />

          <p className="text-xs text-center text-muted-foreground">
            Lupa password? Hubungi administrator sistem Anda
          </p>
        </div>
      </div>
    </div>
  );
}
