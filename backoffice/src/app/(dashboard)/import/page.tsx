"use client";

import { useRef, useState } from "react";
import Header from "@/components/layout/Header";
import { Button } from "@/components/ui/button";
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from "@/components/ui/card";
import { Badge } from "@/components/ui/badge";
import { apiClient, getErrorMessage } from "@/lib/api-client";
import {
  Download,
  Upload,
  CheckCircle2,
  XCircle,
  AlertTriangle,
  Loader2,
  FileSpreadsheet,
  Info,
} from "lucide-react";

/* ── Types ─────────────────────────────────────────────────────────────────── */

interface ImportRowError {
  row: number;
  field?: string;
  value?: string;
  message: string;
}

interface ImportResult {
  import_id: string;
  resource: string;
  total_rows: number;
  imported: number;
  skipped: number;
  errors: ImportRowError[];
  imported_at: string;
}

type UploadState = "idle" | "uploading" | "success" | "error";

interface ResourceInfo {
  slug: string;
  label: string;
  description: string;
  note?: string;
  order: number;
}

/* ── Resource definitions ──────────────────────────────────────────────────── */

const RESOURCES: ResourceInfo[] = [
  {
    slug: "divisions",
    label: "Divisi",
    description: "Satuan organisasi (divisi, departemen, sub-departemen).",
    note: "Upload pertama kali — resource lain bergantung pada divisi.",
    order: 1,
  },
  {
    slug: "positions",
    label: "Jabatan",
    description: "Jabatan struktural yang dimiliki tiap divisi.",
    note: "Upload setelah Divisi selesai.",
    order: 2,
  },
  {
    slug: "users",
    label: "Karyawan",
    description: "Akun karyawan: ID, nama, email, password awal, role, divisi, jabatan, atasan.",
    note: "Upload setelah Divisi & Jabatan selesai.",
    order: 3,
  },
  {
    slug: "kpi-indicators",
    label: "KPI Indikator",
    description: "Master indikator KPI (kode, nama, kategori BSC, bobot).",
    order: 4,
  },
  {
    slug: "kpi-targets",
    label: "KPI Target",
    description: "Target KPI per periode, per karyawan atau per divisi.",
    note: "Upload setelah KPI Indikator & Karyawan selesai.",
    order: 5,
  },
  {
    slug: "rkap",
    label: "RKAP",
    description:
      "Template 2 sheet: RKAP_HEADER (satu header per tahun) + RKAP_ITEM (kegiatan anggaran).",
    order: 6,
  },
  {
    slug: "work-cards",
    label: "Work Card",
    description: "Kartu kerja (tugas, timeline, prioritas, tipe proyek PSN/PMN/TL).",
    note: "Upload setelah Karyawan & KPI Indikator selesai.",
    order: 7,
  },
];

/* ── Helpers ───────────────────────────────────────────────────────────────── */

const API_BASE = process.env.NEXT_PUBLIC_API_URL ?? "http://localhost:8000";

function templateUrl(slug: string) {
  return `${API_BASE}/api/v1/import/template/${slug}`;
}

/* ── Sub-components ────────────────────────────────────────────────────────── */

function ResultPanel({ result }: { result: ImportResult }) {
  const hasErrors = result.errors.length > 0;
  return (
    <div className="mt-3 rounded-md border text-xs overflow-hidden">
      {/* Summary bar */}
      <div
        className={`flex items-center gap-3 px-3 py-2 ${
          hasErrors ? "bg-amber-50 border-b border-amber-200" : "bg-green-50 border-b border-green-200"
        }`}
      >
        {hasErrors ? (
          <AlertTriangle size={14} className="text-amber-500 shrink-0" />
        ) : (
          <CheckCircle2 size={14} className="text-green-600 shrink-0" />
        )}
        <span className="font-medium">
          {result.imported} baris berhasil diimpor
          {result.skipped > 0 && `, ${result.skipped} dilewati`}
          {result.errors.length > 0 && `, ${result.errors.length} error`}
          {` dari ${result.total_rows} total baris`}
        </span>
      </div>

      {/* Error list */}
      {hasErrors && (
        <div className="max-h-48 overflow-y-auto divide-y divide-border">
          {result.errors.map((err, i) => (
            <div key={i} className="flex items-start gap-2 px-3 py-1.5">
              <XCircle size={12} className="text-red-500 mt-0.5 shrink-0" />
              <div>
                <span className="font-medium text-foreground">Baris {err.row}</span>
                {err.field && (
                  <span className="ml-1 text-muted-foreground">({err.field})</span>
                )}
                <span className="ml-1 text-muted-foreground">— {err.message}</span>
              </div>
            </div>
          ))}
        </div>
      )}
    </div>
  );
}

/* ── Resource card ─────────────────────────────────────────────────────────── */

function ResourceCard({ info }: { info: ResourceInfo }) {
  const fileRef = useRef<HTMLInputElement>(null);
  const [uploadState, setUploadState] = useState<UploadState>("idle");
  const [result, setResult] = useState<ImportResult | null>(null);
  const [errorMsg, setErrorMsg] = useState<string>("");
  const [fileName, setFileName] = useState<string>("");

  const handleFileChange = async (e: React.ChangeEvent<HTMLInputElement>) => {
    const file = e.target.files?.[0];
    if (!file) return;
    setFileName(file.name);
    setUploadState("uploading");
    setResult(null);
    setErrorMsg("");

    const formData = new FormData();
    formData.append("file", file);

    try {
      const token =
        typeof window !== "undefined" ? localStorage.getItem("pmp_bo_token") : null;
      const { data } = await apiClient.post<ImportResult>(
        `/import/${info.slug}`,
        formData,
        {
          headers: {
            "Content-Type": "multipart/form-data",
            ...(token ? { Authorization: `Bearer ${token}` } : {}),
          },
        }
      );
      setResult(data);
      setUploadState("success");
    } catch (err) {
      setErrorMsg(getErrorMessage(err));
      setUploadState("error");
    }

    // Reset so same file can be re-uploaded
    if (fileRef.current) fileRef.current.value = "";
  };

  const stateColors: Record<UploadState, string> = {
    idle: "border-border",
    uploading: "border-blue-300 bg-blue-50/30",
    success: result?.errors.length ? "border-amber-300 bg-amber-50/20" : "border-green-300 bg-green-50/20",
    error: "border-red-300 bg-red-50/20",
  };

  return (
    <Card className={`transition-colors ${stateColors[uploadState]}`}>
      <CardHeader className="pb-2">
        <div className="flex items-start justify-between gap-2">
          <div className="flex items-center gap-2">
            <span className="flex items-center justify-center w-5 h-5 rounded-full bg-primary/10 text-primary text-[10px] font-bold shrink-0">
              {info.order}
            </span>
            <CardTitle className="text-sm">{info.label}</CardTitle>
          </div>
          <Badge variant="outline" className="text-[10px] font-mono shrink-0">
            {info.slug}
          </Badge>
        </div>
        <CardDescription className="text-xs">{info.description}</CardDescription>
        {info.note && (
          <div className="flex items-start gap-1 mt-1">
            <Info size={11} className="text-blue-500 mt-0.5 shrink-0" />
            <span className="text-[11px] text-blue-600">{info.note}</span>
          </div>
        )}
      </CardHeader>

      <CardContent className="pt-0">
        <div className="flex items-center gap-2">
          {/* Download template */}
          <a
            href={templateUrl(info.slug)}
            download
            className="inline-flex items-center gap-1.5 rounded-md border border-border bg-background px-3 py-1.5 text-xs font-medium text-foreground hover:bg-accent transition-colors"
          >
            <Download size={12} />
            Download Template
          </a>

          {/* Upload file */}
          <Button
            size="sm"
            variant={uploadState === "success" ? "outline" : "default"}
            className="text-xs h-7 gap-1.5"
            onClick={() => fileRef.current?.click()}
            disabled={uploadState === "uploading"}
          >
            {uploadState === "uploading" ? (
              <>
                <Loader2 size={12} className="animate-spin" />
                Mengimpor…
              </>
            ) : (
              <>
                <Upload size={12} />
                Upload & Import
              </>
            )}
          </Button>

          <input
            ref={fileRef}
            type="file"
            accept=".xlsx"
            className="hidden"
            onChange={handleFileChange}
          />

          {/* Status badge */}
          {uploadState === "success" && result && (
            <Badge
              variant="outline"
              className={`text-[10px] ${
                result.errors.length === 0
                  ? "text-green-700 border-green-300"
                  : "text-amber-700 border-amber-300"
              }`}
            >
              {result.imported} imported
            </Badge>
          )}
          {uploadState === "error" && (
            <span className="text-xs text-red-600">{errorMsg}</span>
          )}
          {fileName && uploadState !== "idle" && (
            <span className="text-[10px] text-muted-foreground truncate max-w-[140px]">
              {fileName}
            </span>
          )}
        </div>

        {result && <ResultPanel result={result} />}
      </CardContent>
    </Card>
  );
}

/* ── Page ──────────────────────────────────────────────────────────────────── */

export default function ImportPage() {
  return (
    <>
      <Header title="Import Data Massal" />
      <div className="flex-1 overflow-y-auto p-6">
        {/* Legend */}
        <div className="mb-5 rounded-lg border border-blue-200 bg-blue-50/60 px-4 py-3">
          <div className="flex items-center gap-2 mb-1.5">
            <FileSpreadsheet size={15} className="text-blue-600" />
            <span className="text-sm font-semibold text-blue-800">Cara penggunaan</span>
          </div>
          <ol className="text-xs text-blue-700 space-y-0.5 list-decimal list-inside">
            <li>Download template Excel untuk resource yang diinginkan.</li>
            <li>
              Isi data mulai dari <strong>baris ke-6</strong> (baris 1–5 adalah header,
              deskripsi, dan contoh).
            </li>
            <li>
              Kolom bertanda <strong>*</strong> (latar kuning) adalah <strong>wajib</strong>.
              Kolom lain opsional.
            </li>
            <li>
              Untuk kolom referensi (divisi, jabatan, karyawan) isi <strong>kode</strong>{" "}
              atau <strong>employee_id</strong> — bukan UUID.
            </li>
            <li>Upload file menggunakan tombol <strong>Upload &amp; Import</strong>.</li>
            <li>
              Urutan upload yang disarankan: <strong>1 → 2 → 3 → 4 → 5 → 6 → 7</strong>.
            </li>
          </ol>
        </div>

        {/* Resource cards */}
        <div className="grid grid-cols-1 gap-3 xl:grid-cols-2">
          {RESOURCES.sort((a, b) => a.order - b.order).map((info) => (
            <ResourceCard key={info.slug} info={info} />
          ))}
        </div>
      </div>
    </>
  );
}
