"use client";

import { Building2, Users, Target, FileSpreadsheet, TrendingUp } from "lucide-react";
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";
import Header from "@/components/layout/Header";
import { useUsers } from "@/features/users/hooks/useUsers";
import { useDivisions } from "@/features/organisasi/hooks/useOrg";
import { useKpiIndicators } from "@/features/kpi/hooks/useKpi";
import { useRkapList } from "@/features/rkap/hooks/useRkap";
import { useAuthStore } from "@/store/auth.store";
import { formatDate } from "@/lib/utils";

export default function DashboardPage() {
  const { user } = useAuthStore();
  const { data: users } = useUsers(1, 1);
  const { data: divisions } = useDivisions(1, 1);
  const { data: indicators } = useKpiIndicators(1, 1);
  const { data: rkap } = useRkapList(1, 5);

  const stats = [
    {
      label: "Total Pengguna",
      value: users?.total ?? "—",
      icon: <Users size={18} className="text-blue-400" />,
      bg: "bg-blue-500/10",
    },
    {
      label: "Divisi / Unit",
      value: divisions?.total ?? "—",
      icon: <Building2 size={18} className="text-violet-400" />,
      bg: "bg-violet-500/10",
    },
    {
      label: "Indikator KPI",
      value: indicators?.total ?? "—",
      icon: <Target size={18} className="text-emerald-400" />,
      bg: "bg-emerald-500/10",
    },
    {
      label: "Dokumen RKAP",
      value: rkap?.total ?? "—",
      icon: <FileSpreadsheet size={18} className="text-amber-400" />,
      bg: "bg-amber-500/10",
    },
  ];

  return (
    <>
      <Header title="Dashboard" />
      <div className="flex-1 overflow-y-auto p-6 space-y-6">
        {/* Welcome */}
        <div className="rounded-xl bg-gradient-to-r from-primary/20 to-primary/5 border border-primary/20 px-6 py-5">
          <div className="flex items-center gap-3">
            <TrendingUp size={22} className="text-primary" />
            <div>
              <h2 className="text-base font-semibold text-foreground">
                Selamat datang, {user?.full_name?.split(" ")[0]}!
              </h2>
              <p className="text-xs text-muted-foreground mt-0.5">
                PMP Horizon Admin Panel · {formatDate(new Date().toISOString())}
              </p>
            </div>
          </div>
        </div>

        {/* Stats */}
        <div className="grid grid-cols-2 lg:grid-cols-4 gap-4">
          {stats.map((s) => (
            <Card key={s.label} className="border-border">
              <CardContent className="pt-5 pb-4">
                <div className="flex items-start justify-between">
                  <div>
                    <p className="text-xs text-muted-foreground">{s.label}</p>
                    <p className="text-2xl font-bold text-foreground mt-1">{s.value}</p>
                  </div>
                  <div className={`p-2 rounded-lg ${s.bg}`}>{s.icon}</div>
                </div>
              </CardContent>
            </Card>
          ))}
        </div>

        {/* Recent RKAP */}
        <Card className="border-border">
          <CardHeader className="pb-3">
            <CardTitle className="text-sm font-semibold flex items-center gap-2">
              <FileSpreadsheet size={15} className="text-muted-foreground" />
              RKAP Terbaru
            </CardTitle>
          </CardHeader>
          <CardContent>
            {rkap?.items.length === 0 && (
              <p className="text-xs text-muted-foreground">Belum ada data RKAP.</p>
            )}
            <div className="space-y-2">
              {rkap?.items.map((r) => (
                <div
                  key={r.id}
                  className="flex items-center justify-between rounded-lg bg-muted/40 px-3 py-2.5"
                >
                  <div>
                    <p className="text-sm font-medium text-foreground">{r.title}</p>
                    <p className="text-xs text-muted-foreground">
                      {r.year} · {r.item_count} item
                    </p>
                  </div>
                  <span
                    className={`text-[10px] font-semibold px-2 py-0.5 rounded-full ${
                      r.status === "approved"
                        ? "bg-emerald-500/20 text-emerald-400"
                        : r.status === "rejected"
                        ? "bg-red-500/20 text-red-400"
                        : "bg-amber-500/20 text-amber-400"
                    }`}
                  >
                    {r.status.toUpperCase()}
                  </span>
                </div>
              ))}
            </div>
          </CardContent>
        </Card>
      </div>
    </>
  );
}
