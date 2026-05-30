import { Metadata } from "next";
import Header from "@/components/layout/Header";
import KpiConfigTab from "@/features/kpi/components/KpiConfigTab";

export const metadata: Metadata = { title: "KPI Konfigurasi Target — PMP Horizon" };

export default function KpiKonfigurasiPage() {
  return (
    <>
      <Header title="KPI — Konfigurasi Target" />
      <div className="flex-1 overflow-y-auto p-6">
        <KpiConfigTab />
      </div>
    </>
  );
}
