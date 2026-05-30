"use client";

import { useState } from "react";
import { useForm } from "react-hook-form";
import { zodResolver } from "@hookform/resolvers/zod";
import { z } from "zod";
import { Plus, Pencil, Trash2, Loader2 } from "lucide-react";
import { Button } from "@/components/ui/button";
import { Input } from "@/components/ui/input";
import { Label } from "@/components/ui/label";
import { Textarea } from "@/components/ui/textarea";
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
  useRkapItems,
  useCreateRkapItem,
  useUpdateRkapItem,
  useDeleteRkapItem,
} from "../hooks/useRkap";
import { useDivisions } from "@/features/organisasi/hooks/useOrg";
import type { RKAPItemResponse } from "@/types/api";
import { formatCurrency } from "@/lib/utils";
import { getErrorMessage } from "@/lib/api-client";

const schema = z.object({
  division_id: z.string().min(1, "Pilih divisi"),
  activity_name: z.string().min(3).max(300),
  budget_planned: z.coerce.number().min(0),
  budget_realized: z.coerce.number().min(0).optional(),
  q1_target: z.coerce.number().min(0).optional(),
  q2_target: z.coerce.number().min(0).optional(),
  q3_target: z.coerce.number().min(0).optional(),
  q4_target: z.coerce.number().min(0).optional(),
  notes: z.string().optional(),
});
type FormData = z.infer<typeof schema>;

interface Props {
  rkapId: string;
}

export default function RkapItemsTable({ rkapId }: Props) {
  const [open, setOpen] = useState(false);
  const [editTarget, setEditTarget] = useState<RKAPItemResponse | null>(null);
  const [deleteTarget, setDeleteTarget] = useState<RKAPItemResponse | null>(null);
  const [serverError, setServerError] = useState<string | null>(null);

  const { data, isLoading } = useRkapItems(rkapId);
  const { data: divData } = useDivisions();
  const createMutation = useCreateRkapItem();
  const updateMutation = useUpdateRkapItem();
  const deleteMutation = useDeleteRkapItem();

  const divMap = Object.fromEntries((divData?.items ?? []).map((d) => [d.id, d.name]));

  const { register, handleSubmit, reset, formState: { errors, isSubmitting } } = useForm<FormData>({ resolver: zodResolver(schema) });

  const openCreate = () => {
    reset({ division_id: "", activity_name: "", budget_planned: 0, budget_realized: 0, notes: "" });
    setEditTarget(null);
    setServerError(null);
    setOpen(true);
  };

  const openEdit = (item: RKAPItemResponse) => {
    reset({
      division_id: item.division_id,
      activity_name: item.activity_name,
      budget_planned: Number(item.budget_planned),
      budget_realized: Number(item.budget_realized),
      q1_target: item.q1_target ? Number(item.q1_target) : undefined,
      q2_target: item.q2_target ? Number(item.q2_target) : undefined,
      q3_target: item.q3_target ? Number(item.q3_target) : undefined,
      q4_target: item.q4_target ? Number(item.q4_target) : undefined,
      notes: item.notes ?? "",
    });
    setEditTarget(item);
    setServerError(null);
    setOpen(true);
  };

  const onSubmit = async (values: FormData) => {
    setServerError(null);
    try {
      const body = {
        ...values,
        notes: values.notes || undefined,
        budget_realized: values.budget_realized ?? 0,
      };
      if (editTarget) {
        await updateMutation.mutateAsync({ rkapId, itemId: editTarget.id, body });
      } else {
        await createMutation.mutateAsync({ rkapId, body });
      }
      setOpen(false);
    } catch (err) {
      setServerError(getErrorMessage(err));
    }
  };

  const onDelete = async () => {
    if (!deleteTarget) return;
    try {
      await deleteMutation.mutateAsync({ rkapId, itemId: deleteTarget.id });
      setDeleteTarget(null);
    } catch (err) {
      alert(getErrorMessage(err));
    }
  };

  const items = data?.items ?? [];

  // Totals
  const totalPlanned = items.reduce((s, i) => s + Number(i.budget_planned), 0);
  const totalRealized = items.reduce((s, i) => s + Number(i.budget_realized), 0);

  return (
    <div className="space-y-4">
      <div className="flex items-center justify-between">
        <div className="flex gap-6 text-sm">
          <span className="text-muted-foreground">
            Total Direncanakan: <span className="font-semibold text-foreground">{formatCurrency(totalPlanned)}</span>
          </span>
          <span className="text-muted-foreground">
            Total Realisasi: <span className="font-semibold text-primary">{formatCurrency(totalRealized)}</span>
          </span>
        </div>
        <Button size="sm" onClick={openCreate} className="gap-1.5 h-8 text-xs">
          <Plus size={13} /> Tambah Item
        </Button>
      </div>

      <div className="rounded-lg border border-border overflow-hidden">
        <Table>
          <TableHeader>
            <TableRow>
              <TableHead>Kegiatan</TableHead>
              <TableHead>Divisi</TableHead>
              <TableHead>Anggaran (Rp)</TableHead>
              <TableHead>Realisasi (Rp)</TableHead>
              <TableHead>Serapan</TableHead>
              <TableHead>Q1</TableHead>
              <TableHead>Q2</TableHead>
              <TableHead>Q3</TableHead>
              <TableHead>Q4</TableHead>
              <TableHead className="text-right">Aksi</TableHead>
            </TableRow>
          </TableHeader>
          <TableBody>
            {isLoading && (
              <TableRow>
                <TableCell colSpan={10} className="text-center py-8">
                  <Loader2 size={18} className="animate-spin mx-auto text-muted-foreground" />
                </TableCell>
              </TableRow>
            )}
            {!isLoading && items.length === 0 && (
              <TableRow>
                <TableCell colSpan={10} className="text-center py-8 text-muted-foreground text-sm">
                  Belum ada item anggaran.
                </TableCell>
              </TableRow>
            )}
            {items.map((item) => {
              const pct = Number(item.absorption_pct);
              return (
                <TableRow key={item.id}>
                  <TableCell>
                    <p className="text-sm font-medium max-w-48 truncate">{item.activity_name}</p>
                    {item.notes && <p className="text-xs text-muted-foreground truncate max-w-48">{item.notes}</p>}
                  </TableCell>
                  <TableCell className="text-xs text-muted-foreground">
                    {divMap[item.division_id] ?? "—"}
                  </TableCell>
                  <TableCell className="text-sm">{formatCurrency(Number(item.budget_planned))}</TableCell>
                  <TableCell className="text-sm">{formatCurrency(Number(item.budget_realized))}</TableCell>
                  <TableCell>
                    <div className="flex items-center gap-2">
                      <div className="w-16 bg-muted rounded-full h-1.5">
                        <div
                          className={`h-1.5 rounded-full ${pct >= 90 ? "bg-emerald-500" : pct >= 70 ? "bg-amber-500" : "bg-red-500"}`}
                          style={{ width: `${Math.min(pct, 100)}%` }}
                        />
                      </div>
                      <span className={`text-xs font-semibold ${pct >= 90 ? "text-emerald-400" : pct >= 70 ? "text-amber-400" : "text-red-400"}`}>
                        {pct.toFixed(1)}%
                      </span>
                    </div>
                  </TableCell>
                  <TableCell className="text-xs text-muted-foreground">{item.q1_target ?? "—"}</TableCell>
                  <TableCell className="text-xs text-muted-foreground">{item.q2_target ?? "—"}</TableCell>
                  <TableCell className="text-xs text-muted-foreground">{item.q3_target ?? "—"}</TableCell>
                  <TableCell className="text-xs text-muted-foreground">{item.q4_target ?? "—"}</TableCell>
                  <TableCell className="text-right">
                    <div className="flex justify-end gap-1">
                      <Button variant="ghost" size="icon" className="h-7 w-7" onClick={() => openEdit(item)}>
                        <Pencil size={12} />
                      </Button>
                      <Button
                        variant="ghost"
                        size="icon"
                        className="h-7 w-7 text-destructive hover:text-destructive"
                        onClick={() => setDeleteTarget(item)}
                      >
                        <Trash2 size={12} />
                      </Button>
                    </div>
                  </TableCell>
                </TableRow>
              );
            })}
          </TableBody>
        </Table>
      </div>

      {/* Create/Edit Dialog */}
      <Dialog open={open} onOpenChange={setOpen}>
        <DialogContent className="max-w-lg">
          <DialogHeader>
            <DialogTitle className="text-sm">{editTarget ? "Edit Item Anggaran" : "Tambah Item Anggaran"}</DialogTitle>
          </DialogHeader>
          <form onSubmit={handleSubmit(onSubmit)} className="space-y-3 mt-2">
            <div className="space-y-1.5">
              <Label className="text-xs">Nama Kegiatan *</Label>
              <Input {...register("activity_name")} className="h-8 text-sm" placeholder="Pengadaan peralatan produksi..." />
              {errors.activity_name && <p className="text-xs text-destructive">{errors.activity_name.message}</p>}
            </div>
            <div className="grid grid-cols-2 gap-3">
              <div className="space-y-1.5">
                <Label className="text-xs">Divisi *</Label>
                <select {...register("division_id")} className="w-full h-8 text-sm rounded-md border border-input bg-card px-2">
                  <option value="">— Pilih divisi —</option>
                  {(divData?.items ?? []).map((d) => (
                    <option key={d.id} value={d.id}>{d.name}</option>
                  ))}
                </select>
                {errors.division_id && <p className="text-xs text-destructive">{errors.division_id.message}</p>}
              </div>
              <div className="space-y-1.5">
                <Label className="text-xs">Anggaran (Rp) *</Label>
                <Input {...register("budget_planned")} type="number" className="h-8 text-sm" />
              </div>
            </div>
            <div className="space-y-1.5">
              <Label className="text-xs">Realisasi s.d. sekarang (Rp)</Label>
              <Input {...register("budget_realized")} type="number" className="h-8 text-sm" defaultValue={0} />
            </div>
            <div>
              <Label className="text-xs mb-1.5 block">Target per Kuartal (opsional)</Label>
              <div className="grid grid-cols-4 gap-2">
                {(["q1_target", "q2_target", "q3_target", "q4_target"] as const).map((q, i) => (
                  <div key={q} className="space-y-1">
                    <Label className="text-[10px] text-muted-foreground">Q{i + 1}</Label>
                    <Input {...register(q)} type="number" step="0.01" className="h-7 text-xs" />
                  </div>
                ))}
              </div>
            </div>
            <div className="space-y-1.5">
              <Label className="text-xs">Catatan</Label>
              <Textarea {...register("notes")} className="text-sm resize-none" rows={2} />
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
          <DialogHeader><DialogTitle className="text-sm">Hapus Item?</DialogTitle></DialogHeader>
          <p className="text-sm text-muted-foreground">
            Kegiatan <span className="font-medium text-foreground">"{deleteTarget?.activity_name}"</span> akan dihapus.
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
