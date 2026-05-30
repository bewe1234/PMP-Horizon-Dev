"use client";

import { useState } from "react";
import { useRouter } from "next/navigation";
import { useForm } from "react-hook-form";
import { zodResolver } from "@hookform/resolvers/zod";
import { z } from "zod";
import { Plus, Eye, Pencil, Trash2, Loader2 } from "lucide-react";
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
import { useRkapList, useCreateRkap, useUpdateRkap, useDeleteRkap } from "../hooks/useRkap";
import type { RKAPResponse } from "@/types/api";
import { formatDate, formatCurrency } from "@/lib/utils";
import { getErrorMessage } from "@/lib/api-client";
import { APPROVAL_STATUS_LABELS, APPROVAL_STATUS_VARIANTS } from "@/lib/constants";

const createSchema = z.object({
  year: z.coerce.number().min(2020).max(2099),
  title: z.string().min(3).max(200),
  description: z.string().optional(),
  total_budget: z.coerce.number().min(0).optional(),
});
type CreateData = z.infer<typeof createSchema>;

const editSchema = z.object({
  title: z.string().min(3).max(200),
  description: z.string().optional(),
  total_budget: z.coerce.number().min(0).optional(),
  status: z.enum(["pending", "approved", "rejected", "revision"]),
});
type EditData = z.infer<typeof editSchema>;

export default function RkapTable() {
  const router = useRouter();
  const [createOpen, setCreateOpen] = useState(false);
  const [editTarget, setEditTarget] = useState<RKAPResponse | null>(null);
  const [deleteTarget, setDeleteTarget] = useState<RKAPResponse | null>(null);
  const [serverError, setServerError] = useState<string | null>(null);

  const { data, isLoading } = useRkapList();
  const createMutation = useCreateRkap();
  const updateMutation = useUpdateRkap();
  const deleteMutation = useDeleteRkap();

  const createForm = useForm<CreateData>({ resolver: zodResolver(createSchema), defaultValues: { year: new Date().getFullYear() } });
  const editForm = useForm<EditData>({ resolver: zodResolver(editSchema) });

  const openCreate = () => {
    createForm.reset({ year: new Date().getFullYear(), title: "", description: "", total_budget: 0 });
    setServerError(null);
    setCreateOpen(true);
  };

  const openEdit = (r: RKAPResponse) => {
    editForm.reset({
      title: r.title,
      description: r.description ?? "",
      total_budget: Number(r.total_budget),
      status: r.status,
    });
    setEditTarget(r);
    setServerError(null);
  };

  const onCreateSubmit = async (values: CreateData) => {
    setServerError(null);
    try {
      await createMutation.mutateAsync({ ...values, description: values.description || undefined });
      setCreateOpen(false);
    } catch (err) {
      setServerError(getErrorMessage(err));
    }
  };

  const onEditSubmit = async (values: EditData) => {
    if (!editTarget) return;
    setServerError(null);
    try {
      await updateMutation.mutateAsync({ id: editTarget.id, body: { ...values, description: values.description || undefined } });
      setEditTarget(null);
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

  const rkaps = data?.items ?? [];

  return (
    <div className="space-y-4">
      <div className="flex items-center justify-between">
        <p className="text-sm text-muted-foreground">
          Total: <span className="font-medium text-foreground">{data?.total ?? 0}</span> dokumen RKAP
        </p>
        <Button size="sm" onClick={openCreate} className="gap-1.5 h-8 text-xs">
          <Plus size={13} /> Buat RKAP
        </Button>
      </div>

      <div className="rounded-lg border border-border overflow-hidden">
        <Table>
          <TableHeader>
            <TableRow>
              <TableHead>Tahun</TableHead>
              <TableHead>Judul</TableHead>
              <TableHead>Total Anggaran</TableHead>
              <TableHead>Item</TableHead>
              <TableHead>Status</TableHead>
              <TableHead>Disetujui Oleh</TableHead>
              <TableHead>Dibuat</TableHead>
              <TableHead className="text-right">Aksi</TableHead>
            </TableRow>
          </TableHeader>
          <TableBody>
            {isLoading && (
              <TableRow>
                <TableCell colSpan={8} className="text-center py-8">
                  <Loader2 size={18} className="animate-spin mx-auto text-muted-foreground" />
                </TableCell>
              </TableRow>
            )}
            {!isLoading && rkaps.length === 0 && (
              <TableRow>
                <TableCell colSpan={8} className="text-center py-8 text-muted-foreground text-sm">
                  Belum ada dokumen RKAP.
                </TableCell>
              </TableRow>
            )}
            {rkaps.map((r) => (
              <TableRow key={r.id}>
                <TableCell>
                  <span className="text-sm font-bold text-primary">{r.year}</span>
                </TableCell>
                <TableCell>
                  <p className="text-sm font-medium">{r.title}</p>
                  {r.description && <p className="text-xs text-muted-foreground truncate max-w-48">{r.description}</p>}
                </TableCell>
                <TableCell className="text-sm font-medium">
                  {formatCurrency(Number(r.total_budget))}
                </TableCell>
                <TableCell>
                  <span className="text-sm">{r.item_count}</span>
                </TableCell>
                <TableCell>
                  <Badge variant={APPROVAL_STATUS_VARIANTS[r.status]} className="text-[10px]">
                    {APPROVAL_STATUS_LABELS[r.status]}
                  </Badge>
                </TableCell>
                <TableCell className="text-xs text-muted-foreground">
                  {r.approved_by?.full_name ?? "—"}
                </TableCell>
                <TableCell className="text-xs text-muted-foreground">
                  {formatDate(r.created_at)}
                </TableCell>
                <TableCell className="text-right">
                  <div className="flex justify-end gap-1">
                    <Button
                      variant="ghost"
                      size="icon"
                      className="h-7 w-7"
                      onClick={() => router.push(`/rkap/${r.id}`)}
                      title="Lihat Item"
                    >
                      <Eye size={12} />
                    </Button>
                    <Button
                      variant="ghost"
                      size="icon"
                      className="h-7 w-7"
                      onClick={() => openEdit(r)}
                      title="Edit"
                    >
                      <Pencil size={12} />
                    </Button>
                    <Button
                      variant="ghost"
                      size="icon"
                      className="h-7 w-7 text-destructive hover:text-destructive"
                      onClick={() => setDeleteTarget(r)}
                      title="Hapus"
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

      {/* Create Dialog */}
      <Dialog open={createOpen} onOpenChange={setCreateOpen}>
        <DialogContent className="max-w-md">
          <DialogHeader><DialogTitle className="text-sm">Buat Dokumen RKAP</DialogTitle></DialogHeader>
          <form onSubmit={createForm.handleSubmit(onCreateSubmit)} className="space-y-3 mt-2">
            <div className="grid grid-cols-2 gap-3">
              <div className="space-y-1.5">
                <Label className="text-xs">Tahun *</Label>
                <Input {...createForm.register("year")} type="number" className="h-8 text-sm" />
                {createForm.formState.errors.year && <p className="text-xs text-destructive">{createForm.formState.errors.year.message}</p>}
              </div>
              <div className="space-y-1.5">
                <Label className="text-xs">Total Anggaran (Rp)</Label>
                <Input {...createForm.register("total_budget")} type="number" className="h-8 text-sm" placeholder="0" />
              </div>
            </div>
            <div className="space-y-1.5">
              <Label className="text-xs">Judul *</Label>
              <Input {...createForm.register("title")} className="h-8 text-sm" placeholder="RKAP PT Pindad 2026" />
              {createForm.formState.errors.title && <p className="text-xs text-destructive">{createForm.formState.errors.title.message}</p>}
            </div>
            <div className="space-y-1.5">
              <Label className="text-xs">Deskripsi</Label>
              <Textarea {...createForm.register("description")} className="text-sm resize-none" rows={2} />
            </div>
            {serverError && <p className="text-xs text-destructive bg-destructive/10 px-3 py-2 rounded-md">{serverError}</p>}
            <div className="flex justify-end gap-2 pt-1">
              <Button type="button" variant="outline" size="sm" onClick={() => setCreateOpen(false)}>Batal</Button>
              <Button type="submit" size="sm" disabled={createForm.formState.isSubmitting}>
                {createForm.formState.isSubmitting && <Loader2 size={12} className="mr-1.5 animate-spin" />}Buat
              </Button>
            </div>
          </form>
        </DialogContent>
      </Dialog>

      {/* Edit Dialog */}
      <Dialog open={!!editTarget} onOpenChange={() => setEditTarget(null)}>
        <DialogContent className="max-w-md">
          <DialogHeader><DialogTitle className="text-sm">Edit RKAP {editTarget?.year}</DialogTitle></DialogHeader>
          <form onSubmit={editForm.handleSubmit(onEditSubmit)} className="space-y-3 mt-2">
            <div className="space-y-1.5">
              <Label className="text-xs">Judul *</Label>
              <Input {...editForm.register("title")} className="h-8 text-sm" />
              {editForm.formState.errors.title && <p className="text-xs text-destructive">{editForm.formState.errors.title.message}</p>}
            </div>
            <div className="grid grid-cols-2 gap-3">
              <div className="space-y-1.5">
                <Label className="text-xs">Total Anggaran (Rp)</Label>
                <Input {...editForm.register("total_budget")} type="number" className="h-8 text-sm" />
              </div>
              <div className="space-y-1.5">
                <Label className="text-xs">Status</Label>
                <select {...editForm.register("status")} className="w-full h-8 text-sm rounded-md border border-input bg-card px-2">
                  <option value="pending">Menunggu</option>
                  <option value="approved">Disetujui</option>
                  <option value="rejected">Ditolak</option>
                  <option value="revision">Revisi</option>
                </select>
              </div>
            </div>
            <div className="space-y-1.5">
              <Label className="text-xs">Deskripsi</Label>
              <Textarea {...editForm.register("description")} className="text-sm resize-none" rows={2} />
            </div>
            {serverError && <p className="text-xs text-destructive bg-destructive/10 px-3 py-2 rounded-md">{serverError}</p>}
            <div className="flex justify-end gap-2 pt-1">
              <Button type="button" variant="outline" size="sm" onClick={() => setEditTarget(null)}>Batal</Button>
              <Button type="submit" size="sm" disabled={editForm.formState.isSubmitting}>
                {editForm.formState.isSubmitting && <Loader2 size={12} className="mr-1.5 animate-spin" />}Simpan
              </Button>
            </div>
          </form>
        </DialogContent>
      </Dialog>

      {/* Delete */}
      <Dialog open={!!deleteTarget} onOpenChange={() => setDeleteTarget(null)}>
        <DialogContent className="max-w-sm">
          <DialogHeader><DialogTitle className="text-sm">Hapus RKAP?</DialogTitle></DialogHeader>
          <p className="text-sm text-muted-foreground">
            RKAP <span className="font-medium text-foreground">{deleteTarget?.year} — {deleteTarget?.title}</span> dan semua item-nya akan dihapus.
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
