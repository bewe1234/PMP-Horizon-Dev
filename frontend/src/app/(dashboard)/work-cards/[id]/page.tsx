import { WorkCardDetail } from "@/features/work-cards/components/WorkCardDetail";
import type { Metadata } from "next";

export const metadata: Metadata = { title: "Detail Work Card — PMP Horizon" };

interface Props {
  params: Promise<{ id: string }>;
}

export default async function WorkCardDetailPage({ params }: Props) {
  const { id } = await params;
  return <WorkCardDetail id={id} />;
}
