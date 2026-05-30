"use client";

import Link from "next/link";
import { usePathname } from "next/navigation";
import { cn } from "@/lib/utils";
import {
  LayoutDashboard,
  Building2,
  Users,
  ShieldCheck,
  Target,
  Settings2,
  FileSpreadsheet,
  ChevronDown,
  Zap,
  Upload,
} from "lucide-react";
import { useState } from "react";

interface NavItem {
  label: string;
  href?: string;
  icon: React.ReactNode;
  children?: { label: string; href: string }[];
}

const navItems: NavItem[] = [
  { label: "Dashboard", href: "/", icon: <LayoutDashboard size={16} /> },
  { label: "Organisasi", href: "/organisasi", icon: <Building2 size={16} /> },
  { label: "Pengguna", href: "/users", icon: <Users size={16} /> },
  { label: "Kontrol Akses", href: "/akses", icon: <ShieldCheck size={16} /> },
  {
    label: "KPI",
    icon: <Target size={16} />,
    children: [
      { label: "Indikator", href: "/kpi/indikator" },
      { label: "Konfigurasi Target", href: "/kpi/konfigurasi" },
    ],
  },
  { label: "RKAP", href: "/rkap", icon: <FileSpreadsheet size={16} /> },
  { label: "Import Data", href: "/import", icon: <Upload size={16} /> },
];

export default function Sidebar() {
  const pathname = usePathname();
  const [openGroups, setOpenGroups] = useState<Record<string, boolean>>({ KPI: true });

  const isActive = (href: string) =>
    href === "/" ? pathname === "/" : pathname.startsWith(href);

  return (
    <aside className="flex h-screen w-56 flex-col bg-card border-r border-border">
      {/* Logo */}
      <div className="flex items-center gap-2.5 px-4 py-4 border-b border-border">
        <div className="flex items-center justify-center w-7 h-7 rounded-lg bg-primary">
          <Zap size={14} className="text-primary-foreground" />
        </div>
        <div>
          <span className="text-sm font-bold text-foreground">PMP Horizon</span>
          <p className="text-[10px] text-muted-foreground leading-none mt-0.5">Admin Panel</p>
        </div>
      </div>

      {/* Nav */}
      <nav className="flex-1 overflow-y-auto py-3 px-2 space-y-0.5">
        <p className="px-2 py-1 text-[10px] font-semibold uppercase tracking-wider text-muted-foreground mb-1">
          Menu
        </p>
        {navItems.map((item) => {
          if (item.children) {
            const isGroupActive = item.children.some((c) => pathname.startsWith(c.href));
            const isOpen = openGroups[item.label] ?? isGroupActive;
            return (
              <div key={item.label}>
                <button
                  onClick={() =>
                    setOpenGroups((prev) => ({ ...prev, [item.label]: !prev[item.label] }))
                  }
                  className={cn(
                    "flex w-full items-center justify-between rounded-md px-2.5 py-2 text-sm transition-colors",
                    isGroupActive
                      ? "bg-accent text-foreground"
                      : "text-muted-foreground hover:bg-accent hover:text-foreground"
                  )}
                >
                  <span className="flex items-center gap-2.5">
                    {item.icon}
                    {item.label}
                  </span>
                  <ChevronDown
                    size={13}
                    className={cn("transition-transform", isOpen ? "rotate-180" : "")}
                  />
                </button>
                {isOpen && (
                  <div className="mt-0.5 ml-4 pl-3 border-l border-border space-y-0.5">
                    {item.children.map((child) => (
                      <Link
                        key={child.href}
                        href={child.href}
                        className={cn(
                          "flex items-center rounded-md px-2 py-1.5 text-sm transition-colors",
                          isActive(child.href)
                            ? "bg-primary/15 text-primary font-medium"
                            : "text-muted-foreground hover:bg-accent hover:text-foreground"
                        )}
                      >
                        {child.label}
                      </Link>
                    ))}
                  </div>
                )}
              </div>
            );
          }

          return (
            <Link
              key={item.href}
              href={item.href!}
              className={cn(
                "flex items-center gap-2.5 rounded-md px-2.5 py-2 text-sm transition-colors",
                isActive(item.href!)
                  ? "bg-primary/15 text-primary font-medium"
                  : "text-muted-foreground hover:bg-accent hover:text-foreground"
              )}
            >
              {item.icon}
              {item.label}
            </Link>
          );
        })}
      </nav>

      {/* Footer */}
      <div className="border-t border-border px-4 py-3">
        <div className="flex items-center gap-2">
          <Settings2 size={13} className="text-muted-foreground" />
          <span className="text-xs text-muted-foreground">v1.0.0</span>
        </div>
      </div>
    </aside>
  );
}
