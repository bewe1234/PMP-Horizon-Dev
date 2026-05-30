import { Badge } from "@/components/ui/badge";
import type { WorkCardStatus, WorkCardPriority, SLAStatus } from "@/types/api";

const STATUS_CONFIG: Record<WorkCardStatus, { label: string; variant: "success" | "info" | "warning" | "destructive" | "muted" | "outline" }> = {
  draft:       { label: "Draft",       variant: "muted" },
  assigned:    { label: "Ditugaskan",  variant: "info" },
  in_progress: { label: "Dikerjakan",  variant: "info" },
  review:      { label: "Review",      variant: "warning" },
  done:        { label: "Selesai",     variant: "success" },
  overdue:     { label: "Terlambat",   variant: "destructive" },
  cancelled:   { label: "Dibatalkan",  variant: "muted" },
};

const PRIORITY_CONFIG: Record<WorkCardPriority, { label: string; variant: "destructive" | "warning" | "info" | "muted" }> = {
  critical: { label: "Kritis",   variant: "destructive" },
  high:     { label: "Tinggi",   variant: "warning" },
  medium:   { label: "Sedang",   variant: "info" },
  low:      { label: "Rendah",   variant: "muted" },
};

const SLA_CONFIG: Record<SLAStatus, { label: string; variant: "success" | "warning" | "destructive" }> = {
  on_track: { label: "On Track",  variant: "success" },
  at_risk:  { label: "At Risk",   variant: "warning" },
  breached: { label: "Breached",  variant: "destructive" },
};

export function WorkCardStatusBadge({ status }: { status: WorkCardStatus }) {
  const cfg = STATUS_CONFIG[status];
  return <Badge variant={cfg.variant}>{cfg.label}</Badge>;
}

export function WorkCardPriorityBadge({ priority }: { priority: WorkCardPriority }) {
  const cfg = PRIORITY_CONFIG[priority];
  return <Badge variant={cfg.variant}>{cfg.label}</Badge>;
}

export function SLAStatusBadge({ status }: { status: SLAStatus }) {
  const cfg = SLA_CONFIG[status];
  return <Badge variant={cfg.variant}>{cfg.label}</Badge>;
}
