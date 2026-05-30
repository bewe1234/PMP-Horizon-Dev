import { KPIDashboard } from "@/features/kpi/components/KPIDashboard";
import type { Metadata } from "next";

export const metadata: Metadata = { title: "KPI Saya — PMP Horizon" };

export default function KPIPage() {
  return (
    <div className="space-y-6">
      <div>
        <h1 className="text-2xl font-bold">KPI Saya</h1>
        <p className="text-muted-foreground text-sm mt-1">
          Monitor pencapaian indikator kinerja utama per periode
        </p>
      </div>
      <KPIDashboard />
    </div>
  );
}
