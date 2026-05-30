"use client";

import { useState } from "react";
import {
  RadarChart, Radar, PolarGrid, PolarAngleAxis, PolarRadiusAxis,
  BarChart, Bar, XAxis, YAxis, CartesianGrid, Tooltip, ResponsiveContainer,
} from "recharts";
import { TrendingUp, Target, Award, AlertTriangle, XCircle } from "lucide-react";

import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";
import { Badge } from "@/components/ui/badge";
import {
  Select, SelectContent, SelectItem, SelectTrigger, SelectValue,
} from "@/components/ui/select";
import { useMyKPIDashboard } from "../hooks/useKPI";
import { formatNumber } from "@/lib/utils";
import type { KPIScoreStatus } from "@/types/api";

const SCORE_STATUS_CONFIG: Record<KPIScoreStatus, { label: string; color: string; badgeVariant: "success" | "info" | "warning" | "destructive" }> = {
  exceed:   { label: "Melebihi",  color: "#10b981", badgeVariant: "success" },
  achieve:  { label: "Tercapai",  color: "#3b82f6", badgeVariant: "info" },
  below:    { label: "Di Bawah",  color: "#f59e0b", badgeVariant: "warning" },
  critical: { label: "Kritis",    color: "#ef4444", badgeVariant: "destructive" },
};

export function KPIDashboard() {
  const currentYear = new Date().getFullYear();
  const currentMonth = new Date().getMonth() + 1;

  const [year, setYear] = useState(currentYear);
  const [month, setMonth] = useState(currentMonth);

  const { data, isLoading, error } = useMyKPIDashboard(year, month);

  const years = Array.from({ length: 4 }, (_, i) => currentYear - i);
  const months = [
    "Januari", "Februari", "Maret", "April", "Mei", "Juni",
    "Juli", "Agustus", "September", "Oktober", "November", "Desember",
  ];

  const summaryCards = [
    {
      label: "Melebihi Target",
      value: data?.exceed_count ?? 0,
      icon: Award,
      color: "text-emerald-600",
      bg: "bg-emerald-50",
    },
    {
      label: "Tercapai",
      value: data?.achieve_count ?? 0,
      icon: TrendingUp,
      color: "text-blue-600",
      bg: "bg-blue-50",
    },
    {
      label: "Di Bawah Target",
      value: data?.below_count ?? 0,
      icon: AlertTriangle,
      color: "text-amber-600",
      bg: "bg-amber-50",
    },
    {
      label: "Kritis",
      value: data?.critical_count ?? 0,
      icon: XCircle,
      color: "text-red-600",
      bg: "bg-red-50",
    },
  ];

  const barData = data?.scores.map((s) => ({
    name: s.scored_date.slice(0, 7),
    Achievement: parseFloat(s.achievement_pct),
    fill: SCORE_STATUS_CONFIG[s.status].color,
  })) ?? [];

  return (
    <div className="space-y-6">
      {/* Period Selector */}
      <div className="flex items-center gap-3 flex-wrap">
        <Select value={String(year)} onValueChange={(v) => setYear(Number(v))}>
          <SelectTrigger className="w-28">
            <SelectValue />
          </SelectTrigger>
          <SelectContent>
            {years.map((y) => (
              <SelectItem key={y} value={String(y)}>{y}</SelectItem>
            ))}
          </SelectContent>
        </Select>

        <Select value={String(month)} onValueChange={(v) => setMonth(Number(v))}>
          <SelectTrigger className="w-36">
            <SelectValue />
          </SelectTrigger>
          <SelectContent>
            {months.map((m, i) => (
              <SelectItem key={i + 1} value={String(i + 1)}>{m}</SelectItem>
            ))}
          </SelectContent>
        </Select>

        {data && (
          <div className="ml-auto text-right">
            <p className="text-xs text-muted-foreground">Skor Keseluruhan</p>
            <p className="text-2xl font-bold text-primary">{formatNumber(data.overall_score)}%</p>
          </div>
        )}
      </div>

      {isLoading ? (
        <div className="grid grid-cols-2 lg:grid-cols-4 gap-4">
          {Array.from({ length: 4 }).map((_, i) => (
            <div key={i} className="h-24 bg-muted animate-pulse rounded-xl" />
          ))}
        </div>
      ) : error ? (
        <div className="text-center py-16 text-muted-foreground">
          <div className="text-4xl mb-3">📊</div>
          <p>Data KPI untuk periode ini belum tersedia</p>
        </div>
      ) : data ? (
        <>
          {/* Summary cards */}
          <div className="grid grid-cols-2 lg:grid-cols-4 gap-4">
            {summaryCards.map((item) => (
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

          {/* Charts row */}
          <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
            {/* Bar chart */}
            <Card>
              <CardHeader>
                <CardTitle className="text-sm">Achievement per Indikator (%)</CardTitle>
              </CardHeader>
              <CardContent>
                {barData.length === 0 ? (
                  <div className="h-48 flex items-center justify-center text-sm text-muted-foreground">
                    Belum ada data skor
                  </div>
                ) : (
                  <ResponsiveContainer width="100%" height={200}>
                    <BarChart data={barData} margin={{ top: 0, right: 0, left: -20, bottom: 0 }}>
                      <CartesianGrid strokeDasharray="3 3" stroke="#f1f5f9" />
                      <XAxis dataKey="name" tick={{ fontSize: 11 }} />
                      <YAxis domain={[0, 150]} tick={{ fontSize: 11 }} unit="%" />
                      <Tooltip formatter={(v) => [`${v}%`, "Achievement"]} />
                      <Bar dataKey="Achievement" radius={[4, 4, 0, 0]} fill="#3b82f6" />
                    </BarChart>
                  </ResponsiveContainer>
                )}
              </CardContent>
            </Card>

            {/* Score table */}
            <Card>
              <CardHeader>
                <CardTitle className="text-sm">Detail Skor KPI</CardTitle>
              </CardHeader>
              <CardContent>
                {data.scores.length === 0 ? (
                  <div className="h-48 flex items-center justify-center text-sm text-muted-foreground">
                    Belum ada skor pada periode ini
                  </div>
                ) : (
                  <div className="space-y-3 max-h-48 overflow-y-auto">
                    {data.scores.map((score) => {
                      const cfg = SCORE_STATUS_CONFIG[score.status];
                      return (
                        <div key={score.id} className="flex items-center justify-between gap-2">
                          <div className="flex items-center gap-2 flex-1 min-w-0">
                            <Target className="h-4 w-4 text-muted-foreground shrink-0" />
                            <div className="min-w-0">
                              <p className="text-xs font-medium truncate">
                                {score.scored_date}
                              </p>
                              <p className="text-xs text-muted-foreground">
                                Aktual: {formatNumber(score.actual_value)}
                              </p>
                            </div>
                          </div>
                          <div className="text-right shrink-0">
                            <p className="text-sm font-bold">{formatNumber(score.achievement_pct)}%</p>
                            <Badge variant={cfg.badgeVariant} className="text-[10px] py-0">
                              {cfg.label}
                            </Badge>
                          </div>
                        </div>
                      );
                    })}
                  </div>
                )}
              </CardContent>
            </Card>
          </div>
        </>
      ) : null}
    </div>
  );
}
