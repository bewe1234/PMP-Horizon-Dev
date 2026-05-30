"use client";

import { LogOut, User } from "lucide-react";
import { Button } from "@/components/ui/button";
import {
  DropdownMenu,
  DropdownMenuContent,
  DropdownMenuItem,
  DropdownMenuLabel,
  DropdownMenuSeparator,
  DropdownMenuTrigger,
} from "@/components/ui/dropdown-menu";
import { useAuthStore } from "@/store/auth.store";
import { useLogout } from "@/features/auth/hooks/useAuth";
import { getInitials } from "@/lib/utils";
import { ROLE_LABELS } from "@/lib/constants";

export default function Header({ title }: { title?: string }) {
  const { user } = useAuthStore();
  const logout = useLogout();

  return (
    <header className="flex h-14 items-center justify-between border-b border-border bg-card px-6">
      <div>
        {title && <h1 className="text-base font-semibold text-foreground">{title}</h1>}
      </div>

      <div className="flex items-center gap-3">
        {user && (
          <DropdownMenu>
            <DropdownMenuTrigger asChild>
              <Button variant="ghost" className="flex items-center gap-2 h-8 px-2">
                <div className="flex items-center justify-center w-7 h-7 rounded-full bg-primary text-primary-foreground text-xs font-bold">
                  {getInitials(user.full_name)}
                </div>
                <div className="text-left hidden sm:block">
                  <p className="text-xs font-medium text-foreground leading-tight">
                    {user.full_name}
                  </p>
                  <p className="text-[10px] text-muted-foreground leading-tight">
                    {ROLE_LABELS[user.role] ?? user.role}
                  </p>
                </div>
              </Button>
            </DropdownMenuTrigger>
            <DropdownMenuContent align="end" className="w-48">
              <DropdownMenuLabel className="text-xs">
                <div className="font-medium">{user.full_name}</div>
                <div className="text-muted-foreground font-normal">{user.email}</div>
              </DropdownMenuLabel>
              <DropdownMenuSeparator />
              <DropdownMenuItem className="text-xs gap-2">
                <User size={13} /> Profil
              </DropdownMenuItem>
              <DropdownMenuSeparator />
              <DropdownMenuItem
                className="text-xs gap-2 text-destructive focus:text-destructive"
                onClick={logout}
              >
                <LogOut size={13} /> Keluar
              </DropdownMenuItem>
            </DropdownMenuContent>
          </DropdownMenu>
        )}
      </div>
    </header>
  );
}
