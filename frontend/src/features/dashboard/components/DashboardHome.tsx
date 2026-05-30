"use client";

import Link from "next/link";
import {
  ClipboardList, BarChart3, TrendingUp, Clock, CheckCircle2, AlertTriangle,
} from "lucide-react";
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";
import { Button } from "@/components/ui/button";
import { Progress } from "@/components/ui/progress";
import { WorkCardStatusBadge, SLAStatusBadge } from "@/features/work-cards/components/StatusBadge";
import { useMyTasks } from "@/features/work-cards/hooks/useWorkCards";
import { useMyKPIDashboard } from "@/features/kpi/hooks/useKPI";
import { useAuthStore } from "@/store/auth.store";
import { formatDate, formatNumber } from "@/lib/utils";

export function DashboardHome() {
  const { user } = useAuthStore();
  const { data: tasks = [], isLoading: tasksLoading } = useMyTasks();

  const now = new Date();
  const { data: kpiData } = useMyKPIDashboard(now.getFullYear(), now.getMonth() + 1);

  const activeTasks = tasks.filter((t) =>
    ["assigned", "in_progress", "review"].includes(t.status)
  );
  const overdueTasks = tasks.filter((t) => t.status === "overdue");
  const doneTasks = tasks.filter((t) => t.status === "done");

  const stats = [
    {
      label: "Tugas Aktif",
      value: activeTasks.length,
      icon: ClipboardList,
      color: "text-blue-600",
      bg: "bg-blue-50",
    },
    {
      label: "Terlambat",
      value: overdueTasks.length,
      icon: AlertTriangle,
      color: "text-red-600",
      bg: "bg-red-50",
    },
    {
      label: "Selesai",
      value: doneTasks.length,
      icon: CheckCircle2,
      color: "text-emerald-600",
      bg: "bg-emerald-50",
    },
    {
      label: "KPI Score",
      value: kpiData ? `${formatNumber(kpiData.overall_score)}%` : "-",
      icon: TrendingUp,
      color: "text-purple-600",
      bg: "bg-purple-50",
    },
  ];

  const greetingHour = now.getHours();
  const greeting =
    greetingHour < 11 ? "Selamat pagi" : greetingHour < 15 ? "Selamat siang" : "Selamat sore";

  return (
    <div className="space-y-6">
      {/* Greeting */}
      <div>
        <h1 className="text-2xl font-bold">
          {greeting}, {user?.full_name.split(" ")[0]} 👋
        </h1>
        <p className="text-muted-foreground mt-1 text-sm">
          {formatDate(now.toISOString(), "EEEE, dd MMMM yyyy")} · Berikut ringkasan pekerjaan Anda hari ini
        </p>
      </div>

      {/* Stats */}
      <div className="grid grid-cols-2 lg:grid-cols-4 gap-4">
        {stats.map((item) => (
          <Card key={item.label}>
            <CardContent className="p-5">
              <div className={`inline-flex p-2 rounded-lg ${item.bg} mb-3`}>
                <item.icon className={`h-5 w-5 ${item.color}`} />
              </div>
              <p className="text-2xl font-bold">{item.value}</p>
              <p className="text-xs text-muted-foreground mt-0.5">{item.label}</p>
            </CardContent>
          </Card>
        ))}
      </div>

      {/* Active tasks preview */}
      <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
        <Card>
          <CardHeader className="flex flex-row items-center justify-between pb-3">
            <CardTitle className="text-sm">Tugas Aktif Saya</CardTitle>
            <Button variant="ghost" size="sm" asChild>
              <Link href="/work-cards">Lihat Semua</Link>
            </Button>
          </CardHeader>
          <CardContent className="space-y-3">
            {tasksLoading ? (
              Array.from({ length: 3 }).map((_, i) => (
                <div key={i} className="h-16 bg-muted animate-pulse rounded-lg" />
              ))
            ) : activeTasks.length === 0 ? (
              <div className="text-center py-8 text-muted-foreground text-sm">
                <Clock className="h-8 w-8 mx-auto mb-2 opacity-30" />
                Tidak ada tugas aktif
              </div>
            ) : (
              activeTasks.slice(0, 5).map((task) => (
                <Link key={task.id} href={`/work-cards/${task.id}`}>
                  <div className="p-3 rounded-lg border hover:border-primary/30 hover:bg-accent/30 transition-all group">
                    <div className="flex items-start justify-between gap-2 mb-2">
                      <p className="text-sm font-medium line-clamp-1 group-hover:text-primary transition-colors">
                        {task.title}
                      </p>
                      <WorkCardStatusBadge status={task.status} />
                    </div>
                    <div className="flex items-center justify-between gap-2">
                      <div className="flex-1">
                        <Progress value={task.progress_pct} className="h-1.5" />
                      </div>
                      <div className="flex items-center gap-2 shrink-0">
                        <SLAStatusBadge status={task.sla_status} />
                        <span className="text-xs text-muted-foreground">
                          {formatDate(task.planned_end)}
                        </span>
                      </div>
                    </div>
                  </div>
                </Link>
              ))
            )}
          </CardContent>
        </Card>

        {/* KPI summary */}
        <Card>
          <CardHeader className="flex flex-row items-center justify-between pb-3">
            <CardTitle className="text-sm">KPI Bulan Ini</CardTitle>
            <Button variant="ghost" size="sm" asChild>
              <Link href="/kpi">Detail</Link>
            </Button>
          </CardHeader>
          <CardContent>
            {!kpiData ? (
              <div className="text-center py-8 text-muted-foreground text-sm">
                <BarChart3 className="h-8 w-8 mx-auto mb-2 opacity-30" />
                Data KPI belum tersedia
              </div>
            ) : (
              <div className="space-y-4">
                <div className="flex items-end gap-3">
                  <div>
                    <p className="text-4xl font-bold text-primary">
                      {formatNumber(kpiData.overall_score)}%
                    </p>
                    <p className="text-xs text-muted-foreground mt-0.5">Skor keseluruhan</p>
                  </div>
                </div>

                <div className="grid grid-cols-2 gap-3">
                  {[
                    { label: "Melebihi", count: kpiData.exceed_count, color: "text-emerald-600" },
                    { label: "Tercapai", count: kpiData.achieve_count, color: "text-blue-600" },
                    { label: "Di Bawah", count: kpiData.below_count, color: "text-amber-600" },
                    { label: "Kritis", count: kpiData.critical_count, color: "text-red-600" },
                  ].map((item) => (
                    <div key={item.label} className="rounded-lg bg-secondary p-3">
                      <p className={`text-lg font-bold ${item.color}`}>{item.count}</p>
                      <p className="text-xs text-muted-foreground">{item.label}</p>
                    </div>
                  ))}
                </div>
              </div>
            )}
          </CardContent>
        </Card>
      </div>
    </div>
  );
}
