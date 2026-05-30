import { Metadata } from "next";
import Header from "@/components/layout/Header";
import IndicatorsTab from "@/features/kpi/components/IndicatorsTab";

export const metadata: Metadata = { title: "KPI Indikator — PMP Horizon" };

export default function KpiIndikatorPage() {
  return (
    <>
      <Header title="KPI — Indikator" />
      <div className="flex-1 overflow-y-auto p-6">
        <IndicatorsTab />
      </div>
    </>
  );
}
