"use client";

import { useState } from "react";
import { Plus, Filter, Search } from "lucide-react";

import { Button } from "@/components/ui/button";
import { Input } from "@/components/ui/input";
import {
  Select,
  SelectContent,
  SelectItem,
  SelectTrigger,
  SelectValue,
} from "@/components/ui/select";
import {
  Dialog,
  DialogContent,
  DialogHeader,
  DialogTitle,
  DialogTrigger,
} from "@/components/ui/dialog";
import { WorkCardCard } from "./WorkCardCard";
import { WorkCardForm } from "./WorkCardForm";
import { useWorkCards, useMyTasks, useCreateWorkCard } from "../hooks/useWorkCards";
import type { WorkCardCreate, WorkCardStatus, WorkCardPriority } from "@/types/api";

interface WorkCardListProps {
  myTasksOnly?: boolean;
}

export function WorkCardList({ myTasksOnly = false }: WorkCardListProps) {
  const [open, setOpen] = useState(false);
  const [search, setSearch] = useState("");
  const [statusFilter, setStatusFilter] = useState<WorkCardStatus | "all">("all");
  const [priorityFilter, setPriorityFilter] = useState<WorkCardPriority | "all">("all");

  const filters = {
    status: statusFilter !== "all" ? statusFilter : undefined,
    priority: priorityFilter !== "all" ? priorityFilter : undefined,
    size: 50,
  };

  const workCardsQuery = useWorkCards(filters);
  const myTasksQuery = useMyTasks();
  const createMutation = useCreateWorkCard();

  const query = myTasksOnly ? myTasksQuery : workCardsQuery;
  const rawItems = myTasksOnly
    ? (myTasksQuery.data ?? [])
    : (workCardsQuery.data?.items ?? []);

  const items = rawItems.filter((c) =>
    search ? c.title.toLowerCase().includes(search.toLowerCase()) : true
  );

  const handleCreate = async (data: WorkCardCreate) => {
    await createMutation.mutateAsync(data);
    setOpen(false);
  };

  return (
    <div className="space-y-5">
      {/* Toolbar */}
      <div className="flex flex-col sm:flex-row gap-3">
        <div className="relative flex-1">
          <Search className="absolute left-3 top-1/2 -translate-y-1/2 h-4 w-4 text-muted-foreground" />
          <Input
            placeholder="Cari work card..."
            className="pl-9"
            value={search}
            onChange={(e) => setSearch(e.target.value)}
          />
        </div>

        {!myTasksOnly && (
          <>
            <Select
              value={statusFilter}
              onValueChange={(v) => setStatusFilter(v as WorkCardStatus | "all")}
            >
              <SelectTrigger className="w-40">
                <Filter className="h-4 w-4 mr-1 text-muted-foreground" />
                <SelectValue placeholder="Status" />
              </SelectTrigger>
              <SelectContent>
                <SelectItem value="all">Semua Status</SelectItem>
                <SelectItem value="draft">Draft</SelectItem>
                <SelectItem value="assigned">Ditugaskan</SelectItem>
                <SelectItem value="in_progress">Dikerjakan</SelectItem>
                <SelectItem value="review">Review</SelectItem>
                <SelectItem value="done">Selesai</SelectItem>
                <SelectItem value="overdue">Terlambat</SelectItem>
              </SelectContent>
            </Select>

            <Select
              value={priorityFilter}
              onValueChange={(v) => setPriorityFilter(v as WorkCardPriority | "all")}
            >
              <SelectTrigger className="w-40">
                <SelectValue placeholder="Prioritas" />
              </SelectTrigger>
              <SelectContent>
                <SelectItem value="all">Semua Prioritas</SelectItem>
                <SelectItem value="critical">Kritis</SelectItem>
                <SelectItem value="high">Tinggi</SelectItem>
                <SelectItem value="medium">Sedang</SelectItem>
                <SelectItem value="low">Rendah</SelectItem>
              </SelectContent>
            </Select>
          </>
        )}

        <Dialog open={open} onOpenChange={setOpen}>
          <DialogTrigger asChild>
            <Button>
              <Plus className="h-4 w-4" />
              Buat Work Card
            </Button>
          </DialogTrigger>
          <DialogContent className="max-w-2xl">
            <DialogHeader>
              <DialogTitle>Buat Work Card Baru</DialogTitle>
            </DialogHeader>
            <WorkCardForm
              onSubmit={handleCreate}
              isLoading={createMutation.isPending}
              onCancel={() => setOpen(false)}
            />
          </DialogContent>
        </Dialog>
      </div>

      {/* Grid */}
      {query.isLoading ? (
        <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-3 gap-4">
          {Array.from({ length: 6 }).map((_, i) => (
            <div key={i} className="h-48 rounded-xl bg-muted animate-pulse" />
          ))}
        </div>
      ) : items.length === 0 ? (
        <div className="text-center py-16 text-muted-foreground">
          <div className="text-4xl mb-3">📋</div>
          <p className="font-medium">Belum ada work card</p>
          <p className="text-sm mt-1">Klik &quot;Buat Work Card&quot; untuk memulai</p>
        </div>
      ) : (
        <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-3 gap-4">
          {items.map((card) => (
            <WorkCardCard key={card.id} card={card} />
          ))}
        </div>
      )}

      {!myTasksOnly && workCardsQuery.data && (
        <p className="text-xs text-muted-foreground text-center">
          Menampilkan {items.length} dari {workCardsQuery.data.total} work card
        </p>
      )}
    </div>
  );
}
