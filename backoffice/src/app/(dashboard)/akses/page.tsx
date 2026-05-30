"use client";

import Header from "@/components/layout/Header";
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";
import { Badge } from "@/components/ui/badge";
import { ShieldCheck } from "lucide-react";

const ROLE_MATRIX = [
  {
    role: "super_admin",
    label: "Super Admin",
    badge: "destructive" as const,
    permissions: [
      "Semua akses admin",
      "Hapus data permanent",
      "Konfigurasi sistem",
      "Manajemen role super_admin",
    ],
  },
  {
    role: "admin",
    label: "Admin",
    badge: "default" as const,
    permissions: [
      "CRUD pengguna",
      "CRUD divisi & jabatan",
      "Konfigurasi KPI",
      "Manajemen RKAP",
    ],
  },
  {
    role: "manager",
    label: "Manager",
    badge: "secondary" as const,
    permissions: [
      "Assign work card ke tim",
      "Lihat KPI divisi",
      "Input KPI target tim",
      "Approval work card level 1",
    ],
  },
  {
    role: "employee",
    label: "Karyawan",
    badge: "outline" as const,
    permissions: [
      "Input progress work card",
      "Submit KPI score personal",
      "Lihat work card sendiri",
      "Lihat KPI personal",
    ],
  },
  {
    role: "viewer",
    label: "Viewer",
    badge: "outline" as const,
    permissions: [
      "Read-only dashboard",
      "Lihat laporan",
      "Tidak bisa input apapun",
      "Tidak bisa approval",
    ],
  },
];

const ENDPOINT_MATRIX = [
  { endpoint: "POST /users", roles: ["super_admin", "admin"] },
  { endpoint: "PATCH /users/:id", roles: ["super_admin", "admin"] },
  { endpoint: "GET /divisions", roles: ["super_admin", "admin", "manager", "employee", "viewer"] },
  { endpoint: "POST /divisions", roles: ["super_admin", "admin"] },
  { endpoint: "DELETE /divisions/:id", roles: ["super_admin", "admin"] },
  { endpoint: "POST /kpi/indicators", roles: ["super_admin", "admin", "manager"] },
  { endpoint: "DELETE /kpi/indicators/:id", roles: ["super_admin", "admin"] },
  { endpoint: "POST /rkap", roles: ["super_admin", "admin", "manager"] },
  { endpoint: "DELETE /rkap/:id", roles: ["super_admin", "admin"] },
  { endpoint: "POST /work-cards", roles: ["super_admin", "admin", "manager", "employee"] },
];

export default function AksesPage() {
  return (
    <>
      <Header title="Kontrol Akses" />
      <div className="flex-1 overflow-y-auto p-6 space-y-6">
        <div className="flex items-center gap-2 text-sm text-muted-foreground">
          <ShieldCheck size={15} />
          <span>Matriks role dan permission sistem PMP Horizon. Readonly — perubahan role dilakukan di menu Pengguna.</span>
        </div>

        {/* Role Cards */}
        <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-4">
          {ROLE_MATRIX.map((r) => (
            <Card key={r.role} className="border-border">
              <CardHeader className="pb-2 pt-4">
                <CardTitle className="text-sm flex items-center gap-2">
                  <Badge variant={r.badge} className="text-[10px]">{r.label}</Badge>
                  <span className="font-mono text-xs text-muted-foreground">{r.role}</span>
                </CardTitle>
              </CardHeader>
              <CardContent>
                <ul className="space-y-1.5">
                  {r.permissions.map((p) => (
                    <li key={p} className="flex items-start gap-2 text-xs text-muted-foreground">
                      <span className="text-emerald-500 mt-0.5">✓</span>
                      {p}
                    </li>
                  ))}
                </ul>
              </CardContent>
            </Card>
          ))}
        </div>

        {/* Endpoint Matrix */}
        <Card className="border-border">
          <CardHeader className="pb-2">
            <CardTitle className="text-sm">Endpoint Authorization Matrix</CardTitle>
          </CardHeader>
          <CardContent>
            <div className="overflow-x-auto">
              <table className="w-full text-xs border-collapse">
                <thead>
                  <tr className="border-b border-border">
                    <th className="text-left py-2 pr-4 font-medium text-muted-foreground">Endpoint</th>
                    {["super_admin", "admin", "manager", "employee", "viewer"].map((role) => (
                      <th key={role} className="py-2 px-2 font-medium text-muted-foreground text-center">{role}</th>
                    ))}
                  </tr>
                </thead>
                <tbody>
                  {ENDPOINT_MATRIX.map((row) => (
                    <tr key={row.endpoint} className="border-b border-border/50 hover:bg-muted/30">
                      <td className="py-2 pr-4 font-mono text-foreground">{row.endpoint}</td>
                      {["super_admin", "admin", "manager", "employee", "viewer"].map((role) => (
                        <td key={role} className="py-2 px-2 text-center">
                          {row.roles.includes(role) ? (
                            <span className="text-emerald-500 font-bold">✓</span>
                          ) : (
                            <span className="text-muted-foreground/40">—</span>
                          )}
                        </td>
                      ))}
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>
          </CardContent>
        </Card>

        {/* Notes */}
        <Card className="border-border border-amber-500/20 bg-amber-500/5">
          <CardContent className="pt-4">
            <p className="text-xs text-amber-400 font-medium mb-2">⚠️ Catatan Keamanan</p>
            <ul className="space-y-1 text-xs text-muted-foreground">
              <li>• Role disimpan di database, <strong className="text-foreground">tidak</strong> di JWT token — perubahan langsung efektif tanpa logout</li>
              <li>• Akun <code className="bg-muted px-1 rounded">super_admin</code> hanya untuk DevOps/System Admin, bukan operasional</li>
              <li>• Nonaktifkan akun karyawan yang resign, jangan hapus — untuk menjaga audit trail</li>
              <li>• Password default wajib diganti saat login pertama</li>
            </ul>
          </CardContent>
        </Card>
      </div>
    </>
  );
}
