import { DashboardHome } from "@/features/dashboard/components/DashboardHome";
import type { Metadata } from "next";

export const metadata: Metadata = { title: "Dashboard — PMP Horizon" };

export default function DashboardPage() {
  return <DashboardHome />;
}
