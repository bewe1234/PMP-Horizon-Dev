import { type ClassValue, clsx } from "clsx";
import { twMerge } from "tailwind-merge";
import { format, formatDistanceToNow, parseISO } from "date-fns";
import { id as idLocale } from "date-fns/locale";

export function cn(...inputs: ClassValue[]) {
  return twMerge(clsx(inputs));
}

export function formatDate(dateStr: string | null | undefined, fmt = "dd MMM yyyy") {
  if (!dateStr) return "-";
  try {
    return format(parseISO(dateStr), fmt, { locale: idLocale });
  } catch {
    return "-";
  }
}

export function formatDateTime(dateStr: string | null | undefined) {
  return formatDate(dateStr, "dd MMM yyyy, HH:mm");
}

export function timeAgo(dateStr: string | null | undefined) {
  if (!dateStr) return "-";
  try {
    return formatDistanceToNow(parseISO(dateStr), { addSuffix: true, locale: idLocale });
  } catch {
    return "-";
  }
}

export function formatNumber(value: string | number | null | undefined, decimals = 1): string {
  if (value === null || value === undefined) return "-";
  const num = typeof value === "string" ? parseFloat(value) : value;
  if (isNaN(num)) return "-";
  return num.toLocaleString("id-ID", {
    minimumFractionDigits: 0,
    maximumFractionDigits: decimals,
  });
}

export function getInitials(name: string): string {
  return name
    .split(" ")
    .slice(0, 2)
    .map((w) => w[0])
    .join("")
    .toUpperCase();
}
