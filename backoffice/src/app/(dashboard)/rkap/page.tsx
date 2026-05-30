import { Metadata } from "next";
import Header from "@/components/layout/Header";
import RkapTable from "@/features/rkap/components/RkapTable";

export const metadata: Metadata = { title: "RKAP — PMP Horizon" };

export default function RkapPage() {
  return (
    <>
      <Header title="RKAP — Rencana Kerja & Anggaran" />
      <div className="flex-1 overflow-y-auto p-6">
        <RkapTable />
      </div>
    </>
  );
}
