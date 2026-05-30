"use client";

import { useState } from "react";
import { useForm } from "react-hook-form";
import { zodResolver } from "@hookform/resolvers/zod";
import { z } from "zod";
import { Plus, Pencil, Trash2, Loader2, ToggleLeft } from "lucide-react";
import { Button } from "@/components/ui/button";
import { Input } from "@/components/ui/input";
import { Label } from "@/components/ui/label";
import { Textarea } from "@/components/ui/textarea";
import { Badge } from "@/components/ui/badge";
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
  useKpiIndicators,
  useCreateIndicator,
  useUpdateIndicator,
  useDeleteIndicator,
} from "../hooks/useKpi";
import { useDivisions } from "@/features/organisasi/hooks/useOrg";
import type { KPIIndicatorResponse } from "@/types/api";
import { getErrorMessage } from "@/lib/api-client";
import {
  KPI_CATEGORY_LABELS,
  KPI_TYPE_LABELS,
} from "@/lib/constants";

const schema = z.object({
  code: z.string().min(1).max(20),
  name: z.string().min(2),
  description: z.string().optional(),
  category: z.enum(["financial", "customer", "internal_process", "learning_growth"]),
  kpi_type: z.enum(["quantitative", "qualitative"]),
  unit: z.string().optional(),
  weight: z.coerce.number().min(0).max(100),
  owner_division_id: z.string().optional(),
});
type FormData = z.infer<typeof schema>;

export default function IndicatorsTab() {
  const [open, setOpen] = useState(false);
  const [editTarget, setEditTarget] = useState<KPIIndicatorResponse | null>(null);
  const [deleteTarget, setDeleteTarget] = useState<KPIIndicatorResponse | null>(null);
  const [serverError, setServerError] = useState<string | null>(null);

  const { data, isLoading } = useKpiIndicators();
  const { data: divData } = useDivisions();
  const createMutation = useCreateIndicator();
  const updateMutation = useUpdateIndicator();
  const deleteMutation = useDeleteIndicator();

  const divMap = Object.fromEntries((divData?.items ?? []).map((d) => [d.id, d.name]));

  const {
    register,
    handleSubmit,
    reset,
    formState: { errors, isSubmitting },
  } = useForm<FormData>({ resolver: zodResolver(schema) });

  const openCreate = () => {
    reset({ code: "", name: "", description: "", category: "financial", kpi_type: "quantitative", unit: "", weight: 10, owner_division_id: "" });
    setEditTarget(null);
    setServerError(null);
    setOpen(true);
  };

  const openEdit = (ind: KPIIndicatorResponse) => {
    reset({
      code: ind.code,
      name: ind.name,
      description: ind.description ?? "",
      category: ind.category,
      kpi_type: ind.kpi_type,
      unit: ind.unit ?? "",
      weight: Number(ind.weight),
      owner_division_id: ind.owner_division_id ?? "",
    });
    setEditTarget(ind);
    setServerError(null);
    setOpen(true);
  };

  const onSubmit = async (values: FormData) => {
    setServerError(null);
    try {
      const body = { ...values, owner_division_id: values.owner_division_id || undefined, description: values.description || undefined, unit: values.unit || undefined };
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

  const indicators = data?.items ?? [];

  return (
    <div className="space-y-4">
      <div className="flex items-center justify-between">
        <p className="text-sm text-muted-foreground">
          Total: <span className="font-medium text-foreground">{data?.total ?? 0}</span> indikator
        </p>
        <Button size="sm" onClick={openCreate} className="gap-1.5 h-8 text-xs">
          <Plus size={13} /> Tambah Indikator
        </Button>
      </div>

      <div className="rounded-lg border border-border overflow-hidden">
        <Table>
          <TableHeader>
            <TableRow>
              <TableHead>Kode</TableHead>
              <TableHead>Nama Indikator</TableHead>
              <TableHead>Kategori</TableHead>
              <TableHead>Tipe</TableHead>
              <TableHead>Satuan</TableHead>
              <TableHead>Bobot</TableHead>
              <TableHead>Divisi Owner</TableHead>
              <TableHead>Status</TableHead>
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
            {!isLoading && indicators.length === 0 && (
              <TableRow>
                <TableCell colSpan={9} className="text-center py-8 text-muted-foreground text-sm">
                  Belum ada indikator KPI.
                </TableCell>
              </TableRow>
            )}
            {indicators.map((ind) => (
              <TableRow key={ind.id}>
                <TableCell>
                  <span className="font-mono text-xs bg-muted px-1.5 py-0.5 rounded">{ind.code}</span>
                </TableCell>
                <TableCell>
                  <p className="text-sm font-medium">{ind.name}</p>
                  {ind.description && <p className="text-xs text-muted-foreground truncate max-w-40">{ind.description}</p>}
                </TableCell>
                <TableCell>
                  <span className="text-xs">{KPI_CATEGORY_LABELS[ind.category]}</span>
                </TableCell>
                <TableCell>
                  <Badge variant="outline" className="text-[10px]">
                    {KPI_TYPE_LABELS[ind.kpi_type]}
                  </Badge>
                </TableCell>
                <TableCell className="text-xs text-muted-foreground">{ind.unit ?? "—"}</TableCell>
                <TableCell>
                  <span className="text-sm font-semibold text-primary">{ind.weight}%</span>
                </TableCell>
                <TableCell className="text-xs text-muted-foreground">
                  {ind.owner_division_id ? divMap[ind.owner_division_id] ?? "—" : "—"}
                </TableCell>
                <TableCell>
                  <Badge variant={ind.is_active ? "success" : "outline"} className="text-[10px]">
                    {ind.is_active ? "Aktif" : "Nonaktif"}
                  </Badge>
                </TableCell>
                <TableCell className="text-right">
                  <div className="flex justify-end gap-1">
                    <Button variant="ghost" size="icon" className="h-7 w-7" onClick={() => openEdit(ind)}>
                      <Pencil size={12} />
                    </Button>
                    <Button
                      variant="ghost"
                      size="icon"
                      className="h-7 w-7 text-destructive hover:text-destructive"
                      onClick={() => setDeleteTarget(ind)}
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
        <DialogContent className="max-w-lg">
          <DialogHeader>
            <DialogTitle className="text-sm">{editTarget ? "Edit Indikator KPI" : "Tambah Indikator KPI"}</DialogTitle>
          </DialogHeader>
          <form onSubmit={handleSubmit(onSubmit)} className="space-y-3 mt-2">
            <div className="grid grid-cols-2 gap-3">
              <div className="space-y-1.5">
                <Label className="text-xs">Kode *</Label>
                <Input {...register("code")} className="h-8 text-sm font-mono" placeholder="KPI-001" disabled={!!editTarget} />
                {errors.code && <p className="text-xs text-destructive">{errors.code.message}</p>}
              </div>
              <div className="space-y-1.5">
                <Label className="text-xs">Bobot (%) *</Label>
                <Input {...register("weight")} type="number" min={0} max={100} className="h-8 text-sm" />
                {errors.weight && <p className="text-xs text-destructive">{errors.weight.message}</p>}
              </div>
            </div>
            <div className="space-y-1.5">
              <Label className="text-xs">Nama Indikator *</Label>
              <Input {...register("name")} className="h-8 text-sm" placeholder="On-Time Delivery Rate" />
              {errors.name && <p className="text-xs text-destructive">{errors.name.message}</p>}
            </div>
            <div className="grid grid-cols-2 gap-3">
              <div className="space-y-1.5">
                <Label className="text-xs">Kategori *</Label>
                <select {...register("category")} className="w-full h-8 text-sm rounded-md border border-input bg-card px-2">
                  {Object.entries(KPI_CATEGORY_LABELS).map(([v, l]) => (
                    <option key={v} value={v}>{l}</option>
                  ))}
                </select>
              </div>
              <div className="space-y-1.5">
                <Label className="text-xs">Tipe *</Label>
                <select {...register("kpi_type")} className="w-full h-8 text-sm rounded-md border border-input bg-card px-2">
                  <option value="quantitative">Kuantitatif</option>
                  <option value="qualitative">Kualitatif</option>
                </select>
              </div>
            </div>
            <div className="grid grid-cols-2 gap-3">
              <div className="space-y-1.5">
                <Label className="text-xs">Satuan</Label>
                <Input {...register("unit")} className="h-8 text-sm" placeholder="%, unit, Rp" />
              </div>
              <div className="space-y-1.5">
                <Label className="text-xs">Divisi Owner</Label>
                <select {...register("owner_division_id")} className="w-full h-8 text-sm rounded-md border border-input bg-card px-2">
                  <option value="">— Pilih —</option>
                  {(divData?.items ?? []).map((d) => (
                    <option key={d.id} value={d.id}>{d.name}</option>
                  ))}
                </select>
              </div>
            </div>
            <div className="space-y-1.5">
              <Label className="text-xs">Deskripsi</Label>
              <Textarea {...register("description")} className="text-sm resize-none" rows={2} />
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

      {/* Delete Dialog */}
      <Dialog open={!!deleteTarget} onOpenChange={() => setDeleteTarget(null)}>
        <DialogContent className="max-w-sm">
          <DialogHeader><DialogTitle className="text-sm">Hapus Indikator?</DialogTitle></DialogHeader>
          <p className="text-sm text-muted-foreground">
            Indikator <span className="font-medium text-foreground">{deleteTarget?.name}</span> dan semua target terkait akan dihapus.
          </p>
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
