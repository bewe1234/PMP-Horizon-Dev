"use client";

import { useState } from "react";
import { useForm } from "react-hook-form";
import { zodResolver } from "@hookform/resolvers/zod";
import { z } from "zod";
import { Plus, Pencil, Trash2, Loader2 } from "lucide-react";
import { Button } from "@/components/ui/button";
import { Input } from "@/components/ui/input";
import { Label } from "@/components/ui/label";
import {
  Dialog,
  DialogContent,
  DialogHeader,
  DialogTitle,
} from "@/components/ui/dialog";
import {
  Table,
  TableBody,
  TableCell,
  TableHead,
  TableHeader,
  TableRow,
} from "@/components/ui/table";
import {
  useKpiTargets,
  useCreateTarget,
  useUpdateTarget,
  useDeleteTarget,
} from "../hooks/useKpi";
import { useKpiIndicators } from "../hooks/useKpi";
import { useDivisions } from "@/features/organisasi/hooks/useOrg";
import type { KPITargetResponse } from "@/types/api";
import { getErrorMessage } from "@/lib/api-client";
import { KPI_PERIOD_LABELS } from "@/lib/constants";

const currentYear = new Date().getFullYear();

const schema = z.object({
  indicator_id: z.string().min(1, "Pilih indikator"),
  division_id: z.string().optional(),
  period: z.enum(["monthly", "quarterly", "semester", "annual"]),
  period_year: z.coerce.number().min(2020).max(2099),
  period_number: z.coerce.number().min(1).max(12),
  target_value: z.coerce.number().min(0),
  minimum_value: z.coerce.number().optional(),
  stretch_value: z.coerce.number().optional(),
});
type FormData = z.infer<typeof schema>;

export default function KpiConfigTab() {
  const [open, setOpen] = useState(false);
  const [editTarget, setEditTarget] = useState<KPITargetResponse | null>(null);
  const [deleteTarget, setDeleteTarget] = useState<KPITargetResponse | null>(null);
  const [serverError, setServerError] = useState<string | null>(null);
  const [filterYear, setFilterYear] = useState(currentYear);

  const { data, isLoading } = useKpiTargets(1, 50, { year: filterYear });
  const { data: indData } = useKpiIndicators(1, 100);
  const { data: divData } = useDivisions();
  const createMutation = useCreateTarget();
  const updateMutation = useUpdateTarget();
  const deleteMutation = useDeleteTarget();

  const indMap = Object.fromEntries((indData?.items ?? []).map((i) => [i.id, i.name]));
  const divMap = Object.fromEntries((divData?.items ?? []).map((d) => [d.id, d.name]));

  const {
    register,
    handleSubmit,
    reset,
    formState: { errors, isSubmitting },
  } = useForm<FormData>({ resolver: zodResolver(schema) });

  const openCreate = () => {
    reset({ indicator_id: "", division_id: "", period: "quarterly", period_year: currentYear, period_number: 1, target_value: 0 });
    setEditTarget(null);
    setServerError(null);
    setOpen(true);
  };

  const openEdit = (t: KPITargetResponse) => {
    reset({
      indicator_id: t.indicator_id,
      division_id: t.division_id ?? "",
      period: t.period,
      period_year: t.period_year,
      period_number: t.period_number,
      target_value: Number(t.target_value),
      minimum_value: t.minimum_value ? Number(t.minimum_value) : undefined,
      stretch_value: t.stretch_value ? Number(t.stretch_value) : undefined,
    });
    setEditTarget(t);
    setServerError(null);
    setOpen(true);
  };

  const onSubmit = async (values: FormData) => {
    setServerError(null);
    try {
      const body = { ...values, division_id: values.division_id || undefined };
      if (editTarget) {
        await updateMutation.mutateAsync({ id: editTarget.id, body });
      } else {
        await createMutation.mutateAsync(body);
      }
      setOpen(false);
    } catch (err) {
      setServerError(getErrorMessage(err));
    }
  };

  const onDelete = async () => {
    if (!deleteTarget) return;
    try {
      await deleteMutation.mutateAsync(deleteTarget.id);
      setDeleteTarget(null);
    } catch (err) {
      alert(getErrorMessage(err));
    }
  };

  const targets = data?.items ?? [];

  return (
    <div className="space-y-4">
      <div className="flex items-center justify-between gap-3">
        <div className="flex items-center gap-2">
          <Label className="text-xs text-muted-foreground">Tahun:</Label>
          <select
            value={filterYear}
            onChange={(e) => setFilterYear(Number(e.target.value))}
            className="h-8 text-sm rounded-md border border-input bg-card px-2"
          >
            {[currentYear - 1, currentYear, currentYear + 1].map((y) => (
              <option key={y} value={y}>{y}</option>
            ))}
          </select>
          <span className="text-sm text-muted-foreground">
            {data?.total ?? 0} target
          </span>
        </div>
        <Button size="sm" onClick={openCreate} className="gap-1.5 h-8 text-xs">
          <Plus size={13} /> Tambah Target
        </Button>
      </div>

      <div className="rounded-lg border border-border overflow-hidden">
        <Table>
          <TableHeader>
            <TableRow>
              <TableHead>Indikator</TableHead>
              <TableHead>Divisi</TableHead>
              <TableHead>Periode</TableHead>
              <TableHead>Tahun</TableHead>
              <TableHead>No.</TableHead>
              <TableHead>Target</TableHead>
              <TableHead>Minimum</TableHead>
              <TableHead>Stretch</TableHead>
              <TableHead className="text-right">Aksi</TableHead>
            </TableRow>
          </TableHeader>
          <TableBody>
            {isLoading && (
              <TableRow>
                <TableCell colSpan={9} className="text-center py-8">
                  <Loader2 size={18} className="animate-spin mx-auto text-muted-foreground" />
                </TableCell>
              </TableRow>
            )}
            {!isLoading && targets.length === 0 && (
              <TableRow>
                <TableCell colSpan={9} className="text-center py-8 text-muted-foreground text-sm">
                  Belum ada konfigurasi target.
                </TableCell>
              </TableRow>
            )}
            {targets.map((t) => (
              <TableRow key={t.id}>
                <TableCell className="text-xs font-medium max-w-32 truncate">
                  {indMap[t.indicator_id] ?? t.indicator_id.slice(0, 8) + "…"}
                </TableCell>
                <TableCell className="text-xs text-muted-foreground">
                  {t.division_id ? divMap[t.division_id] ?? "—" : "—"}
                </TableCell>
                <TableCell className="text-xs">{KPI_PERIOD_LABELS[t.period]}</TableCell>
                <TableCell className="text-xs">{t.period_year}</TableCell>
                <TableCell className="text-xs">{t.period_number}</TableCell>
                <TableCell className="font-semibold text-sm text-primary">{t.target_value}</TableCell>
                <TableCell className="text-xs text-muted-foreground">{t.minimum_value ?? "—"}</TableCell>
                <TableCell className="text-xs text-muted-foreground">{t.stretch_value ?? "—"}</TableCell>
                <TableCell className="text-right">
                  <div className="flex justify-end gap-1">
                    <Button variant="ghost" size="icon" className="h-7 w-7" onClick={() => openEdit(t)}>
                      <Pencil size={12} />
                    </Button>
                    <Button
                      variant="ghost"
                      size="icon"
                      className="h-7 w-7 text-destructive hover:text-destructive"
                      onClick={() => setDeleteTarget(t)}
                    >
                      <Trash2 size={12} />
                    </Button>
                  </div>
                </TableCell>
              </TableRow>
            ))}
          </TableBody>
        </Table>
      </div>

      {/* Create/Edit Dialog */}
      <Dialog open={open} onOpenChange={setOpen}>
        <DialogContent className="max-w-md">
          <DialogHeader>
            <DialogTitle className="text-sm">{editTarget ? "Edit Target KPI" : "Tambah Target KPI"}</DialogTitle>
          </DialogHeader>
          <form onSubmit={handleSubmit(onSubmit)} className="space-y-3 mt-2">
            <div className="space-y-1.5">
              <Label className="text-xs">Indikator *</Label>
              <select {...register("indicator_id")} className="w-full h-8 text-sm rounded-md border border-input bg-card px-2" disabled={!!editTarget}>
                <option value="">— Pilih indikator —</option>
                {(indData?.items ?? []).map((i) => (
                  <option key={i.id} value={i.id}>{i.code} — {i.name}</option>
                ))}
              </select>
              {errors.indicator_id && <p className="text-xs text-destructive">{errors.indicator_id.message}</p>}
            </div>
            <div className="space-y-1.5">
              <Label className="text-xs">Divisi (opsional)</Label>
              <select {...register("division_id")} className="w-full h-8 text-sm rounded-md border border-input bg-card px-2">
                <option value="">— Semua divisi —</option>
                {(divData?.items ?? []).map((d) => (
                  <option key={d.id} value={d.id}>{d.name}</option>
                ))}
              </select>
            </div>
            <div className="grid grid-cols-3 gap-3">
              <div className="space-y-1.5">
                <Label className="text-xs">Periode *</Label>
                <select {...register("period")} className="w-full h-8 text-sm rounded-md border border-input bg-card px-2">
                  <option value="monthly">Bulanan</option>
                  <option value="quarterly">Kuartal</option>
                  <option value="semester">Semester</option>
                  <option value="annual">Tahunan</option>
                </select>
              </div>
              <div className="space-y-1.5">
                <Label className="text-xs">Tahun *</Label>
                <Input {...register("period_year")} type="number" className="h-8 text-sm" />
              </div>
              <div className="space-y-1.5">
                <Label className="text-xs">No. Periode *</Label>
                <Input {...register("period_number")} type="number" min={1} max={12} className="h-8 text-sm" placeholder="1" />
              </div>
            </div>
            <div className="grid grid-cols-3 gap-3">
              <div className="space-y-1.5">
                <Label className="text-xs">Target *</Label>
                <Input {...register("target_value")} type="number" step="0.01" className="h-8 text-sm" />
              </div>
              <div className="space-y-1.5">
                <Label className="text-xs">Minimum</Label>
                <Input {...register("minimum_value")} type="number" step="0.01" className="h-8 text-sm" />
              </div>
              <div className="space-y-1.5">
                <Label className="text-xs">Stretch</Label>
                <Input {...register("stretch_value")} type="number" step="0.01" className="h-8 text-sm" />
              </div>
            </div>
            {serverError && <p className="text-xs text-destructive bg-destructive/10 px-3 py-2 rounded-md">{serverError}</p>}
            <div className="flex justify-end gap-2 pt-1">
              <Button type="button" variant="outline" size="sm" onClick={() => setOpen(false)}>Batal</Button>
              <Button type="submit" size="sm" disabled={isSubmitting}>
                {isSubmitting && <Loader2 size={12} className="mr-1.5 animate-spin" />}
                {editTarget ? "Simpan" : "Tambah"}
              </Button>
            </div>
          </form>
        </DialogContent>
      </Dialog>

      {/* Delete */}
      <Dialog open={!!deleteTarget} onOpenChange={() => setDeleteTarget(null)}>
        <DialogContent className="max-w-sm">
          <DialogHeader><DialogTitle className="text-sm">Hapus Target?</DialogTitle></DialogHeader>
          <p className="text-sm text-muted-foreground">Target ini akan dihapus permanen. Skor yang sudah diinput tidak ikut terhapus.</p>
          <div className="flex justify-end gap-2 mt-2">
            <Button variant="outline" size="sm" onClick={() => setDeleteTarget(null)}>Batal</Button>
            <Button variant="destructive" size="sm" onClick={onDelete} disabled={deleteMutation.isPending}>
              {deleteMutation.isPending && <Loader2 size={12} className="mr-1.5 animate-spin" />}Hapus
            </Button>
          </div>
        </DialogContent>
      </Dialog>
    </div>
  );
}
