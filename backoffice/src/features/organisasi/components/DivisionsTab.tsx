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
  useDivisions,
  useCreateDivision,
  useUpdateDivision,
  useDeleteDivision,
} from "../hooks/useOrg";
import type { DivisionResponse } from "@/types/api";
import { formatDate } from "@/lib/utils";
import { getErrorMessage as getApiError } from "@/lib/api-client";

const schema = z.object({
  name: z.string().min(2, "Min. 2 karakter"),
  code: z.string().min(1, "Kode wajib diisi").max(20),
  description: z.string().optional(),
  parent_id: z.string().optional(),
});
type FormData = z.infer<typeof schema>;

export default function DivisionsTab() {
  const [open, setOpen] = useState(false);
  const [editTarget, setEditTarget] = useState<DivisionResponse | null>(null);
  const [deleteTarget, setDeleteTarget] = useState<DivisionResponse | null>(null);
  const [serverError, setServerError] = useState<string | null>(null);

  const { data, isLoading } = useDivisions();
  const createMutation = useCreateDivision();
  const updateMutation = useUpdateDivision();
  const deleteMutation = useDeleteDivision();

  const {
    register,
    handleSubmit,
    reset,
    formState: { errors, isSubmitting },
  } = useForm<FormData>({ resolver: zodResolver(schema) });

  const openCreate = () => {
    reset({ name: "", code: "", description: "", parent_id: "" });
    setEditTarget(null);
    setServerError(null);
    setOpen(true);
  };

  const openEdit = (div: DivisionResponse) => {
    reset({
      name: div.name,
      code: div.code,
      description: div.description ?? "",
      parent_id: div.parent_id ?? "",
    });
    setEditTarget(div);
    setServerError(null);
    setOpen(true);
  };

  const onSubmit = async (values: FormData) => {
    setServerError(null);
    try {
      const body = {
        name: values.name,
        code: values.code,
        description: values.description || undefined,
        parent_id: values.parent_id || undefined,
      };
      if (editTarget) {
        await updateMutation.mutateAsync({ id: editTarget.id, body });
      } else {
        await createMutation.mutateAsync(body);
      }
      setOpen(false);
    } catch (err) {
      setServerError(getApiError(err));
    }
  };

  const onDelete = async () => {
    if (!deleteTarget) return;
    try {
      await deleteMutation.mutateAsync(deleteTarget.id);
      setDeleteTarget(null);
    } catch (err) {
      alert(getApiError(err));
    }
  };

  const divisions = data?.items ?? [];

  // Build lookup map for parent name
  const divMap = Object.fromEntries(divisions.map((d) => [d.id, d.name]));

  return (
    <div className="space-y-4">
      <div className="flex items-center justify-between">
        <p className="text-sm text-muted-foreground">
          Total: <span className="font-medium text-foreground">{data?.total ?? 0}</span> divisi/unit
        </p>
        <Button size="sm" onClick={openCreate} className="gap-1.5 h-8 text-xs">
          <Plus size={13} /> Tambah Divisi
        </Button>
      </div>

      <div className="rounded-lg border border-border overflow-hidden">
        <Table>
          <TableHeader>
            <TableRow>
              <TableHead>Nama</TableHead>
              <TableHead>Kode</TableHead>
              <TableHead>Divisi Induk</TableHead>
              <TableHead>Deskripsi</TableHead>
              <TableHead>Dibuat</TableHead>
              <TableHead className="text-right">Aksi</TableHead>
            </TableRow>
          </TableHeader>
          <TableBody>
            {isLoading && (
              <TableRow>
                <TableCell colSpan={6} className="text-center py-8">
                  <Loader2 size={18} className="animate-spin mx-auto text-muted-foreground" />
                </TableCell>
              </TableRow>
            )}
            {!isLoading && divisions.length === 0 && (
              <TableRow>
                <TableCell colSpan={6} className="text-center py-8 text-muted-foreground text-sm">
                  Belum ada data divisi.
                </TableCell>
              </TableRow>
            )}
            {divisions.map((div) => (
              <TableRow key={div.id}>
                <TableCell className="font-medium text-sm">{div.name}</TableCell>
                <TableCell>
                  <span className="font-mono text-xs bg-muted px-1.5 py-0.5 rounded">
                    {div.code}
                  </span>
                </TableCell>
                <TableCell className="text-sm text-muted-foreground">
                  {div.parent_id ? divMap[div.parent_id] ?? "—" : "—"}
                </TableCell>
                <TableCell className="text-xs text-muted-foreground max-w-48 truncate">
                  {div.description ?? "—"}
                </TableCell>
                <TableCell className="text-xs text-muted-foreground">
                  {formatDate(div.created_at)}
                </TableCell>
                <TableCell className="text-right">
                  <div className="flex justify-end gap-1">
                    <Button
                      variant="ghost"
                      size="icon"
                      className="h-7 w-7"
                      onClick={() => openEdit(div)}
                    >
                      <Pencil size={12} />
                    </Button>
                    <Button
                      variant="ghost"
                      size="icon"
                      className="h-7 w-7 text-destructive hover:text-destructive"
                      onClick={() => setDeleteTarget(div)}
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

      {/* Create / Edit Dialog */}
      <Dialog open={open} onOpenChange={setOpen}>
        <DialogContent className="max-w-md">
          <DialogHeader>
            <DialogTitle className="text-sm">
              {editTarget ? "Edit Divisi" : "Tambah Divisi"}
            </DialogTitle>
          </DialogHeader>
          <form onSubmit={handleSubmit(onSubmit)} className="space-y-4 mt-2">
            <div className="grid grid-cols-2 gap-3">
              <div className="space-y-1.5">
                <Label className="text-xs">Nama Divisi *</Label>
                <Input {...register("name")} className="h-8 text-sm" placeholder="Divisi Produksi" />
                {errors.name && <p className="text-xs text-destructive">{errors.name.message}</p>}
              </div>
              <div className="space-y-1.5">
                <Label className="text-xs">Kode *</Label>
                <Input
                  {...register("code")}
                  className="h-8 text-sm font-mono"
                  placeholder="DIV-PROD"
                  disabled={!!editTarget}
                />
                {errors.code && <p className="text-xs text-destructive">{errors.code.message}</p>}
              </div>
            </div>
            <div className="space-y-1.5">
              <Label className="text-xs">Divisi Induk (opsional)</Label>
              <select
                {...register("parent_id")}
                className="w-full h-8 text-sm rounded-md border border-input bg-card px-2"
              >
                <option value="">— Tidak ada —</option>
                {divisions
                  .filter((d) => !editTarget || d.id !== editTarget.id)
                  .map((d) => (
                    <option key={d.id} value={d.id}>
                      {d.name}
                    </option>
                  ))}
              </select>
            </div>
            <div className="space-y-1.5">
              <Label className="text-xs">Deskripsi</Label>
              <Textarea
                {...register("description")}
                className="text-sm resize-none"
                rows={2}
                placeholder="Keterangan singkat..."
              />
            </div>
            {serverError && (
              <p className="text-xs text-destructive bg-destructive/10 px-3 py-2 rounded-md">
                {serverError}
              </p>
            )}
            <div className="flex justify-end gap-2 pt-1">
              <Button type="button" variant="outline" size="sm" onClick={() => setOpen(false)}>
                Batal
              </Button>
              <Button type="submit" size="sm" disabled={isSubmitting}>
                {isSubmitting && <Loader2 size={12} className="mr-1.5 animate-spin" />}
                {editTarget ? "Simpan" : "Tambah"}
              </Button>
            </div>
          </form>
        </DialogContent>
      </Dialog>

      {/* Delete Confirm Dialog */}
      <Dialog open={!!deleteTarget} onOpenChange={() => setDeleteTarget(null)}>
        <DialogContent className="max-w-sm">
          <DialogHeader>
            <DialogTitle className="text-sm">Hapus Divisi?</DialogTitle>
          </DialogHeader>
          <p className="text-sm text-muted-foreground">
            Divisi <span className="font-medium text-foreground">{deleteTarget?.name}</span> akan
            dihapus. Aksi ini tidak dapat dibatalkan.
          </p>
          <div className="flex justify-end gap-2 mt-2">
            <Button variant="outline" size="sm" onClick={() => setDeleteTarget(null)}>
              Batal
            </Button>
            <Button
              variant="destructive"
              size="sm"
              onClick={onDelete}
              disabled={deleteMutation.isPending}
            >
              {deleteMutation.isPending && <Loader2 size={12} className="mr-1.5 animate-spin" />}
              Hapus
            </Button>
          </div>
        </DialogContent>
      </Dialog>
    </div>
  );
}
