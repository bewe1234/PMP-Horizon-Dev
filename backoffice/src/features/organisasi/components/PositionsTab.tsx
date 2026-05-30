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
  usePositions,
  useCreatePosition,
  useUpdatePosition,
  useDeletePosition,
  useDivisions,
} from "../hooks/useOrg";
import type { PositionResponse } from "@/types/api";
import { formatDate } from "@/lib/utils";
import { getErrorMessage } from "@/lib/api-client";

const schema = z.object({
  title: z.string().min(2, "Min. 2 karakter"),
  code: z.string().min(1, "Kode wajib diisi"),
  level: z.coerce.number().min(1).max(10),
  division_id: z.string().min(1, "Pilih divisi"),
});
type FormData = z.infer<typeof schema>;

export default function PositionsTab() {
  const [open, setOpen] = useState(false);
  const [editTarget, setEditTarget] = useState<PositionResponse | null>(null);
  const [deleteTarget, setDeleteTarget] = useState<PositionResponse | null>(null);
  const [serverError, setServerError] = useState<string | null>(null);

  const { data, isLoading } = usePositions();
  const { data: divData } = useDivisions();
  const createMutation = useCreatePosition();
  const updateMutation = useUpdatePosition();
  const deleteMutation = useDeletePosition();

  const divMap = Object.fromEntries((divData?.items ?? []).map((d) => [d.id, d.name]));

  const {
    register,
    handleSubmit,
    reset,
    formState: { errors, isSubmitting },
  } = useForm<FormData>({ resolver: zodResolver(schema) });

  const openCreate = () => {
    reset({ title: "", code: "", level: 5, division_id: "" });
    setEditTarget(null);
    setServerError(null);
    setOpen(true);
  };

  const openEdit = (pos: PositionResponse) => {
    reset({
      title: pos.title,
      code: pos.code,
      level: pos.level,
      division_id: pos.division_id,
    });
    setEditTarget(pos);
    setServerError(null);
    setOpen(true);
  };

  const onSubmit = async (values: FormData) => {
    setServerError(null);
    try {
      if (editTarget) {
        await updateMutation.mutateAsync({
          id: editTarget.id,
          body: { title: values.title, level: values.level, division_id: values.division_id },
        });
      } else {
        await createMutation.mutateAsync(values);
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

  const positions = data?.items ?? [];

  return (
    <div className="space-y-4">
      <div className="flex items-center justify-between">
        <p className="text-sm text-muted-foreground">
          Total: <span className="font-medium text-foreground">{data?.total ?? 0}</span> jabatan
        </p>
        <Button size="sm" onClick={openCreate} className="gap-1.5 h-8 text-xs">
          <Plus size={13} /> Tambah Jabatan
        </Button>
      </div>

      <div className="rounded-lg border border-border overflow-hidden">
        <Table>
          <TableHeader>
            <TableRow>
              <TableHead>Jabatan</TableHead>
              <TableHead>Kode</TableHead>
              <TableHead>Level</TableHead>
              <TableHead>Divisi</TableHead>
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
            {!isLoading && positions.length === 0 && (
              <TableRow>
                <TableCell colSpan={6} className="text-center py-8 text-muted-foreground text-sm">
                  Belum ada data jabatan.
                </TableCell>
              </TableRow>
            )}
            {positions.map((pos) => (
              <TableRow key={pos.id}>
                <TableCell className="font-medium text-sm">{pos.title}</TableCell>
                <TableCell>
                  <span className="font-mono text-xs bg-muted px-1.5 py-0.5 rounded">
                    {pos.code}
                  </span>
                </TableCell>
                <TableCell>
                  <span className="text-xs bg-primary/15 text-primary px-2 py-0.5 rounded-full font-medium">
                    L{pos.level}
                  </span>
                </TableCell>
                <TableCell className="text-sm text-muted-foreground">
                  {divMap[pos.division_id] ?? "—"}
                </TableCell>
                <TableCell className="text-xs text-muted-foreground">
                  {formatDate(pos.created_at)}
                </TableCell>
                <TableCell className="text-right">
                  <div className="flex justify-end gap-1">
                    <Button
                      variant="ghost"
                      size="icon"
                      className="h-7 w-7"
                      onClick={() => openEdit(pos)}
                    >
                      <Pencil size={12} />
                    </Button>
                    <Button
                      variant="ghost"
                      size="icon"
                      className="h-7 w-7 text-destructive hover:text-destructive"
                      onClick={() => setDeleteTarget(pos)}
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
            <DialogTitle className="text-sm">
              {editTarget ? "Edit Jabatan" : "Tambah Jabatan"}
            </DialogTitle>
          </DialogHeader>
          <form onSubmit={handleSubmit(onSubmit)} className="space-y-4 mt-2">
            <div className="space-y-1.5">
              <Label className="text-xs">Nama Jabatan *</Label>
              <Input {...register("title")} className="h-8 text-sm" placeholder="General Manager" />
              {errors.title && <p className="text-xs text-destructive">{errors.title.message}</p>}
            </div>
            <div className="grid grid-cols-2 gap-3">
              <div className="space-y-1.5">
                <Label className="text-xs">Kode *</Label>
                <Input
                  {...register("code")}
                  className="h-8 text-sm font-mono"
                  placeholder="GM-PROD"
                  disabled={!!editTarget}
                />
                {errors.code && <p className="text-xs text-destructive">{errors.code.message}</p>}
              </div>
              <div className="space-y-1.5">
                <Label className="text-xs">Level (1–10) *</Label>
                <Input
                  {...register("level")}
                  type="number"
                  min={1}
                  max={10}
                  className="h-8 text-sm"
                />
                {errors.level && (
                  <p className="text-xs text-destructive">{errors.level.message}</p>
                )}
              </div>
            </div>
            <div className="space-y-1.5">
              <Label className="text-xs">Divisi *</Label>
              <select
                {...register("division_id")}
                className="w-full h-8 text-sm rounded-md border border-input bg-card px-2"
              >
                <option value="">— Pilih divisi —</option>
                {(divData?.items ?? []).map((d) => (
                  <option key={d.id} value={d.id}>
                    {d.name}
                  </option>
                ))}
              </select>
              {errors.division_id && (
                <p className="text-xs text-destructive">{errors.division_id.message}</p>
              )}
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

      {/* Delete Confirm */}
      <Dialog open={!!deleteTarget} onOpenChange={() => setDeleteTarget(null)}>
        <DialogContent className="max-w-sm">
          <DialogHeader>
            <DialogTitle className="text-sm">Hapus Jabatan?</DialogTitle>
          </DialogHeader>
          <p className="text-sm text-muted-foreground">
            Jabatan <span className="font-medium text-foreground">{deleteTarget?.title}</span> akan
            dihapus. Pastikan tidak ada karyawan yang masih memegang jabatan ini.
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
