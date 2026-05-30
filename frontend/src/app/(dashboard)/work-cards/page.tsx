import { WorkCardList } from "@/features/work-cards/components/WorkCardList";
import type { Metadata } from "next";

export const metadata: Metadata = { title: "Work Cards — PMP Horizon" };

export default function WorkCardsPage() {
  return (
    <div className="space-y-6">
      <div>
        <h1 className="text-2xl font-bold">Work Cards</h1>
        <p className="text-muted-foreground text-sm mt-1">
          Kelola dan pantau seluruh tugas pekerjaan
        </p>
      </div>
      <WorkCardList />
    </div>
  );
}
