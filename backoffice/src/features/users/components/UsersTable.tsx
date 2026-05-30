"use client";

import { useState } from "react";
import { useForm } from "react-hook-form";
import { zodResolver } from "@hookform/resolvers/zod";
import { z } from "zod";
import { Plus, Pencil, Power, Loader2, Search } from "lucide-react";
import { Button } from "@/components/ui/button";
import { Input } from "@/components/ui/input";
import { Label } from "@/components/ui/label";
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
import { useUsers, useCreateUser, useUpdateUser, useToggleUserActive } from "../hooks/useUsers";
import { useDivisions, usePositions } from "@/features/organisasi/hooks/useOrg";
import type { UserResponse } from "@/types/api";
import { formatDate, getInitials } from "@/lib/utils";
import { getErrorMessage } from "@/lib/api-client";
import { ROLE_LABELS, ROLE_OPTIONS } from "@/lib/constants";

const createSchema = z.object({
  employee_id: z.string().min(1, "NIP wajib diisi"),
  full_name: z.string().min(2, "Min. 2 karakter"),
  email: z.string().email("Format email tidak valid"),
  password: z.string().min(6, "Min. 6 karakter"),
  role: z.enum(["super_admin", "admin", "manager", "employee", "viewer"]),
  phone: z.string().optional(),
  division_id: z.string().optional(),
  position_id: z.string().optional(),
});
type CreateData = z.infer<typeof createSchema>;

const editSchema = z.object({
  full_name: z.string().min(2),
  email: z.string().email(),
  role: z.enum(["super_admin", "admin", "manager", "employee", "viewer"]),
  phone: z.string().optional(),
  division_id: z.string().optional(),
  position_id: z.string().optional(),
});
type EditData = z.infer<typeof editSchema>;

export default function UsersTable() {
  const [page, setPage] = useState(1);
  const [search, setSearch] = useState("");
  const [createOpen, setCreateOpen] = useState(false);
  const [editTarget, setEditTarget] = useState<UserResponse | null>(null);
  const [serverError, setServerError] = useState<string | null>(null);

  const { data, isLoading } = useUsers(page, 20);
  const { data: divData } = useDivisions();
  const { data: posData } = usePositions();
  const createMutation = useCreateUser();
  const updateMutation = useUpdateUser();
  const toggleMutation = useToggleUserActive();

  const divMap = Object.fromEntries((divData?.items ?? []).map((d) => [d.id, d.name]));
  const posMap = Object.fromEntries((posData?.items ?? []).map((p) => [p.id, p.title]));

  // Create form
  const createForm = useForm<CreateData>({ resolver: zodResolver(createSchema) });
  // Edit form
  const editForm = useForm<EditData>({ resolver: zodResolver(editSchema) });

  const openCreate = () => {
    createForm.reset();
    setServerError(null);
    setCreateOpen(true);
  };

  const openEdit = (u: UserResponse) => {
    editForm.reset({
      full_name: u.full_name,
      email: u.email,
      role: u.role,
      phone: u.phone ?? "",
      division_id: u.division_id ?? "",
      position_id: u.position_id ?? "",
    });
    setEditTarget(u);
    setServerError(null);
  };

  const onCreateSubmit = async (values: CreateData) => {
    setServerError(null);
    try {
      await createMutation.mutateAsync({
        ...values,
        division_id: values.division_id || undefined,
        position_id: values.position_id || undefined,
        phone: values.phone || undefined,
      });
      setCreateOpen(false);
    } catch (err) {
      setServerError(getErrorMessage(err));
    }
  };

  const onEditSubmit = async (values: EditData) => {
    if (!editTarget) return;
    setServerError(null);
    try {
      await updateMutation.mutateAsync({
        id: editTarget.id,
        body: {
          ...values,
          division_id: values.division_id || undefined,
          position_id: values.position_id || undefined,
          phone: values.phone || undefined,
        },
      });
      setEditTarget(null);
    } catch (err) {
      setServerError(getErrorMessage(err));
    }
  };

  const users = data?.items ?? [];
  const filteredUsers = search
    ? users.filter(
        (u) =>
          u.full_name.toLowerCase().includes(search.toLowerCase()) ||
          u.email.toLowerCase().includes(search.toLowerCase()) ||
          u.employee_id.toLowerCase().includes(search.toLowerCase())
      )
    : users;

  return (
    <div className="space-y-4">
      <div className="flex items-center justify-between gap-3">
        <div className="relative flex-1 max-w-xs">
          <Search size={13} className="absolute left-2.5 top-1/2 -translate-y-1/2 text-muted-foreground" />
          <Input
            className="h-8 text-sm pl-8"
            placeholder="Cari nama, email, NIP..."
            value={search}
            onChange={(e) => setSearch(e.target.value)}
          />
        </div>
        <Button size="sm" onClick={openCreate} className="gap-1.5 h-8 text-xs">
          <Plus size={13} /> Tambah Pengguna
        </Button>
      </div>

      <div className="rounded-lg border border-border overflow-hidden">
        <Table>
          <TableHeader>
            <TableRow>
              <TableHead>Pengguna</TableHead>
              <TableHead>NIP</TableHead>
              <TableHead>Role</TableHead>
              <TableHead>Divisi</TableHead>
              <TableHead>Jabatan</TableHead>
              <TableHead>Status</TableHead>
              <TableHead>Terdaftar</TableHead>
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
            {!isLoading && filteredUsers.length === 0 && (
              <TableRow>
                <TableCell colSpan={8} className="text-center py-8 text-muted-foreground text-sm">
                  {search ? "Tidak ada hasil pencarian." : "Belum ada data pengguna."}
                </TableCell>
              </TableRow>
            )}
            {filteredUsers.map((u) => (
              <TableRow key={u.id} className={!u.is_active ? "opacity-50" : ""}>
                <TableCell>
                  <div className="flex items-center gap-2.5">
                    <div className="flex items-center justify-center w-7 h-7 rounded-full bg-primary/20 text-primary text-xs font-bold shrink-0">
                      {getInitials(u.full_name)}
                    </div>
                    <div>
                      <p className="text-sm font-medium text-foreground leading-tight">
                        {u.full_name}
                      </p>
                      <p className="text-xs text-muted-foreground">{u.email}</p>
                    </div>
                  </div>
                </TableCell>
                <TableCell>
                  <span className="font-mono text-xs">{u.employee_id}</span>
                </TableCell>
                <TableCell>
                  <Badge
                    variant={
                      u.role === "super_admin"
                        ? "destructive"
                        : u.role === "admin"
                        ? "default"
                        : u.role === "manager"
                        ? "secondary"
                        : "outline"
                    }
                    className="text-[10px]"
                  >
                    {ROLE_LABELS[u.role]}
                  </Badge>
                </TableCell>
                <TableCell className="text-xs text-muted-foreground">
                  {u.division_id ? divMap[u.division_id] ?? "—" : "—"}
                </TableCell>
                <TableCell className="text-xs text-muted-foreground">
                  {u.position_id ? posMap[u.position_id] ?? "—" : "—"}
                </TableCell>
                <TableCell>
                  <Badge variant={u.is_active ? "success" : "outline"} className="text-[10px]">
                    {u.is_active ? "Aktif" : "Nonaktif"}
                  </Badge>
                </TableCell>
                <TableCell className="text-xs text-muted-foreground">
                  {formatDate(u.created_at)}
                </TableCell>
                <TableCell className="text-right">
                  <div className="flex justify-end gap-1">
                    <Button
                      variant="ghost"
                      size="icon"
                      className="h-7 w-7"
                      onClick={() => openEdit(u)}
                      title="Edit"
                    >
                      <Pencil size={12} />
                    </Button>
                    <Button
                      variant="ghost"
                      size="icon"
                      className={`h-7 w-7 ${u.is_active ? "text-destructive hover:text-destructive" : "text-emerald-500 hover:text-emerald-500"}`}
                      onClick={() => toggleMutation.mutate({ id: u.id, active: !u.is_active })}
                      title={u.is_active ? "Nonaktifkan" : "Aktifkan"}
                    >
                      <Power size={12} />
                    </Button>
                  </div>
                </TableCell>
              </TableRow>
            ))}
          </TableBody>
        </Table>
      </div>

      {/* Pagination */}
      {data && data.pages > 1 && (
        <div className="flex items-center justify-between text-xs text-muted-foreground">
          <span>
            Halaman {data.page} dari {data.pages} · Total {data.total} pengguna
          </span>
          <div className="flex gap-1">
            <Button
              variant="outline"
              size="sm"
              className="h-7 text-xs"
              disabled={page <= 1}
              onClick={() => setPage((p) => p - 1)}
            >
              ← Sebelumnya
            </Button>
            <Button
              variant="outline"
              size="sm"
              className="h-7 text-xs"
              disabled={page >= data.pages}
              onClick={() => setPage((p) => p + 1)}
            >
              Berikutnya →
            </Button>
          </div>
        </div>
      )}

      {/* Create Dialog */}
      <Dialog open={createOpen} onOpenChange={setCreateOpen}>
        <DialogContent className="max-w-lg">
          <DialogHeader>
            <DialogTitle className="text-sm">Tambah Pengguna Baru</DialogTitle>
          </DialogHeader>
          <form onSubmit={createForm.handleSubmit(onCreateSubmit)} className="space-y-3 mt-2">
            <div className="grid grid-cols-2 gap-3">
              <div className="space-y-1.5">
                <Label className="text-xs">NIP / Employee ID *</Label>
                <Input {...createForm.register("employee_id")} className="h-8 text-sm" placeholder="P123456" />
                {createForm.formState.errors.employee_id && (
                  <p className="text-xs text-destructive">{createForm.formState.errors.employee_id.message}</p>
                )}
              </div>
              <div className="space-y-1.5">
                <Label className="text-xs">Nama Lengkap *</Label>
                <Input {...createForm.register("full_name")} className="h-8 text-sm" />
                {createForm.formState.errors.full_name && (
                  <p className="text-xs text-destructive">{createForm.formState.errors.full_name.message}</p>
                )}
              </div>
            </div>
            <div className="grid grid-cols-2 gap-3">
              <div className="space-y-1.5">
                <Label className="text-xs">Email *</Label>
                <Input {...createForm.register("email")} type="email" className="h-8 text-sm" />
                {createForm.formState.errors.email && (
                  <p className="text-xs text-destructive">{createForm.formState.errors.email.message}</p>
                )}
              </div>
              <div className="space-y-1.5">
                <Label className="text-xs">Password *</Label>
                <Input {...createForm.register("password")} type="password" className="h-8 text-sm" placeholder="Min. 6 karakter" />
                {createForm.formState.errors.password && (
                  <p className="text-xs text-destructive">{createForm.formState.errors.password.message}</p>
                )}
              </div>
            </div>
            <div className="grid grid-cols-2 gap-3">
              <div className="space-y-1.5">
                <Label className="text-xs">Role *</Label>
                <select {...createForm.register("role")} className="w-full h-8 text-sm rounded-md border border-input bg-card px-2">
                  {ROLE_OPTIONS.map((r) => (
                    <option key={r.value} value={r.value}>{r.label}</option>
                  ))}
                </select>
              </div>
              <div className="space-y-1.5">
                <Label className="text-xs">No. Telepon</Label>
                <Input {...createForm.register("phone")} className="h-8 text-sm" placeholder="08xx" />
              </div>
            </div>
            <div className="grid grid-cols-2 gap-3">
              <div className="space-y-1.5">
                <Label className="text-xs">Divisi</Label>
                <select {...createForm.register("division_id")} className="w-full h-8 text-sm rounded-md border border-input bg-card px-2">
                  <option value="">— Pilih —</option>
                  {(divData?.items ?? []).map((d) => (
                    <option key={d.id} value={d.id}>{d.name}</option>
                  ))}
                </select>
              </div>
              <div className="space-y-1.5">
                <Label className="text-xs">Jabatan</Label>
                <select {...createForm.register("position_id")} className="w-full h-8 text-sm rounded-md border border-input bg-card px-2">
                  <option value="">— Pilih —</option>
                  {(posData?.items ?? []).map((p) => (
                    <option key={p.id} value={p.id}>{p.title}</option>
                  ))}
                </select>
              </div>
            </div>
            {serverError && (
              <p className="text-xs text-destructive bg-destructive/10 px-3 py-2 rounded-md">{serverError}</p>
            )}
            <div className="flex justify-end gap-2 pt-1">
              <Button type="button" variant="outline" size="sm" onClick={() => setCreateOpen(false)}>Batal</Button>
              <Button type="submit" size="sm" disabled={createForm.formState.isSubmitting}>
                {createForm.formState.isSubmitting && <Loader2 size={12} className="mr-1.5 animate-spin" />}
                Tambah
              </Button>
            </div>
          </form>
        </DialogContent>
      </Dialog>

      {/* Edit Dialog */}
      <Dialog open={!!editTarget} onOpenChange={() => setEditTarget(null)}>
        <DialogContent className="max-w-lg">
          <DialogHeader>
            <DialogTitle className="text-sm">Edit Pengguna — {editTarget?.full_name}</DialogTitle>
          </DialogHeader>
          <form onSubmit={editForm.handleSubmit(onEditSubmit)} className="space-y-3 mt-2">
            <div className="grid grid-cols-2 gap-3">
              <div className="space-y-1.5">
                <Label className="text-xs">Nama Lengkap *</Label>
                <Input {...editForm.register("full_name")} className="h-8 text-sm" />
                {editForm.formState.errors.full_name && (
                  <p className="text-xs text-destructive">{editForm.formState.errors.full_name.message}</p>
                )}
              </div>
              <div className="space-y-1.5">
                <Label className="text-xs">Email *</Label>
                <Input {...editForm.register("email")} type="email" className="h-8 text-sm" />
                {editForm.formState.errors.email && (
                  <p className="text-xs text-destructive">{editForm.formState.errors.email.message}</p>
                )}
              </div>
            </div>
            <div className="grid grid-cols-2 gap-3">
              <div className="space-y-1.5">
                <Label className="text-xs">Role *</Label>
                <select {...editForm.register("role")} className="w-full h-8 text-sm rounded-md border border-input bg-card px-2">
                  {ROLE_OPTIONS.map((r) => (
                    <option key={r.value} value={r.value}>{r.label}</option>
                  ))}
                </select>
              </div>
              <div className="space-y-1.5">
                <Label className="text-xs">No. Telepon</Label>
                <Input {...editForm.register("phone")} className="h-8 text-sm" />
              </div>
            </div>
            <div className="grid grid-cols-2 gap-3">
              <div className="space-y-1.5">
                <Label className="text-xs">Divisi</Label>
                <select {...editForm.register("division_id")} className="w-full h-8 text-sm rounded-md border border-input bg-card px-2">
                  <option value="">— Pilih —</option>
                  {(divData?.items ?? []).map((d) => (
                    <option key={d.id} value={d.id}>{d.name}</option>
                  ))}
                </select>
              </div>
              <div className="space-y-1.5">
                <Label className="text-xs">Jabatan</Label>
                <select {...editForm.register("position_id")} className="w-full h-8 text-sm rounded-md border border-input bg-card px-2">
                  <option value="">— Pilih —</option>
                  {(posData?.items ?? []).map((p) => (
                    <option key={p.id} value={p.id}>{p.title}</option>
                  ))}
                </select>
              </div>
            </div>
            {serverError && (
              <p className="text-xs text-destructive bg-destructive/10 px-3 py-2 rounded-md">{serverError}</p>
            )}
            <div className="flex justify-end gap-2 pt-1">
              <Button type="button" variant="outline" size="sm" onClick={() => setEditTarget(null)}>Batal</Button>
              <Button type="submit" size="sm" disabled={editForm.formState.isSubmitting}>
                {editForm.formState.isSubmitting && <Loader2 size={12} className="mr-1.5 animate-spin" />}
                Simpan
              </Button>
            </div>
          </form>
        </DialogContent>
      </Dialog>
    </div>
  );
}
