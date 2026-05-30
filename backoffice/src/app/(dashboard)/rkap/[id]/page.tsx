"use client";

import { use } from "react";
import { useRouter } from "next/navigation";
import { ArrowLeft, Loader2 } from "lucide-react";
import Header from "@/components/layout/Header";
import { Button } from "@/components/ui/button";
import { Badge } from "@/components/ui/badge";
import RkapItemsTable from "@/features/rkap/components/RkapItemsTable";
import { useRkap } from "@/features/rkap/hooks/useRkap";
import { formatCurrency, formatDate } from "@/lib/utils";
import { APPROVAL_STATUS_LABELS, APPROVAL_STATUS_VARIANTS } from "@/lib/constants";

export default function RkapDetailPage({ params }: { params: Promise<{ id: string }> }) {
  const { id } = use(params);
  const router = useRouter();
  const { data: rkap, isLoading } = useRkap(id);

  return (
    <>
      <Header title={rkap ? `RKAP ${rkap.year}` : "RKAP Detail"} />
      <div className="flex-1 overflow-y-auto p-6 space-y-4">
        {/* Back + meta */}
        <div className="flex items-start justify-between gap-4">
          <Button
            variant="ghost"
            size="sm"
            className="gap-1.5 h-8 text-xs -ml-1"
            onClick={() => router.back()}
          >
            <ArrowLeft size={13} /> Kembali ke RKAP
          </Button>
        </div>

        {isLoading && (
          <div className="flex items-center justify-center py-16">
            <Loader2 size={24} className="animate-spin text-muted-foreground" />
          </div>
        )}

        {rkap && (
          <>
            {/* RKAP Info Card */}
            <div className="rounded-xl border border-border bg-card p-5 flex flex-wrap gap-6">
              <div>
                <p className="text-xs text-muted-foreground">Judul</p>
                <p className="text-base font-bold text-foreground mt-0.5">{rkap.title}</p>
              </div>
              <div>
                <p className="text-xs text-muted-foreground">Tahun</p>
                <p className="text-xl font-bold text-primary mt-0.5">{rkap.year}</p>
              </div>
              <div>
                <p className="text-xs text-muted-foreground">Total Anggaran</p>
                <p className="text-base font-semibold text-foreground mt-0.5">
                  {formatCurrency(Number(rkap.total_budget))}
                </p>
              </div>
              <div>
                <p className="text-xs text-muted-foreground">Jumlah Item</p>
                <p className="text-base font-semibold text-foreground mt-0.5">{rkap.item_count}</p>
              </div>
              <div>
                <p className="text-xs text-muted-foreground">Status</p>
                <div className="mt-1">
                  <Badge variant={APPROVAL_STATUS_VARIANTS[rkap.status]} className="text-xs">
                    {APPROVAL_STATUS_LABELS[rkap.status]}
                  </Badge>
                </div>
              </div>
              {rkap.approved_by && (
                <div>
                  <p className="text-xs text-muted-foreground">Disetujui Oleh</p>
                  <p className="text-sm font-medium text-foreground mt-0.5">
                    {rkap.approved_by.full_name}
                  </p>
                  <p className="text-xs text-muted-foreground">
                    {rkap.approved_at ? formatDate(rkap.approved_at) : ""}
                  </p>
                </div>
              )}
              {rkap.description && (
                <div className="w-full">
                  <p className="text-xs text-muted-foreground">Deskripsi</p>
                  <p className="text-sm text-muted-foreground mt-0.5">{rkap.description}</p>
                </div>
              )}
            </div>

            {/* Items Table */}
            <RkapItemsTable rkapId={id} />
          </>
        )}
      </div>
    </>
  );
}
