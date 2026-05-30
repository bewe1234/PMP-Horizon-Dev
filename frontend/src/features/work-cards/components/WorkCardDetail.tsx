"use client";

import { useState } from "react";
import { useForm } from "react-hook-form";
import { zodResolver } from "@hookform/resolvers/zod";
import { z } from "zod";
import {
  ArrowLeft, Calendar, User2, TrendingUp, MessageSquare,
  ChevronRight, Loader2, Send, Clock
} from "lucide-react";
import Link from "next/link";

import { Button } from "@/components/ui/button";
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";
import { Progress } from "@/components/ui/progress";
import { Separator } from "@/components/ui/separator";
import { Input } from "@/components/ui/input";
import { Label } from "@/components/ui/label";
import { Textarea } from "@/components/ui/textarea";
import {
  Select, SelectContent, SelectItem, SelectTrigger, SelectValue,
} from "@/components/ui/select";
import { Avatar, AvatarFallback } from "@/components/ui/avatar";
import {
  WorkCardStatusBadge, WorkCardPriorityBadge, SLAStatusBadge,
} from "./StatusBadge";
import {
  useWorkCard, useWorkCardComments, useChangeStatus,
  useUpdateProgress, useAddComment,
} from "../hooks/useWorkCards";
import { formatDateTime, formatDate, timeAgo, getInitials } from "@/lib/utils";
import type { WorkCardStatus } from "@/types/api";

const commentSchema = z.object({ content: z.string().min(1, "Komentar tidak boleh kosong") });

const STATUS_TRANSITIONS: Record<WorkCardStatus, WorkCardStatus[]> = {
  draft:       ["assigned"],
  assigned:    ["in_progress", "cancelled"],
  in_progress: ["review", "cancelled"],
  review:      ["done", "in_progress"],
  done:        [],
  overdue:     ["in_progress", "cancelled"],
  cancelled:   [],
};

interface WorkCardDetailProps {
  id: string;
}

export function WorkCardDetail({ id }: WorkCardDetailProps) {
  const { data: card, isLoading } = useWorkCard(id);
  const { data: comments = [] } = useWorkCardComments(id);
  const changeStatus = useChangeStatus(id);
  const updateProgress = useUpdateProgress(id);
  const addComment = useAddComment(id);

  const [progressValue, setProgressValue] = useState<number | "">("");
  const [newStatus, setNewStatus] = useState<WorkCardStatus | "">("");

  const {
    register,
    handleSubmit,
    reset,
    formState: { isSubmitting },
  } = useForm<{ content: string }>({ resolver: zodResolver(commentSchema) });

  if (isLoading) {
    return (
      <div className="space-y-4">
        <div className="h-8 w-48 bg-muted animate-pulse rounded" />
        <div className="h-64 bg-muted animate-pulse rounded-xl" />
      </div>
    );
  }

  if (!card) {
    return (
      <div className="text-center py-16 text-muted-foreground">
        Work card tidak ditemukan.
        <Link href="/work-cards" className="block mt-2 text-primary hover:underline">
          Kembali
        </Link>
      </div>
    );
  }

  const allowedStatuses = STATUS_TRANSITIONS[card.status] ?? [];

  const handleStatusChange = async () => {
    if (!newStatus) return;
    await changeStatus.mutateAsync({ status: newStatus });
    setNewStatus("");
  };

  const handleProgressUpdate = async () => {
    if (progressValue === "" || progressValue < 0 || progressValue > 100) return;
    await updateProgress.mutateAsync({ progress_pct: progressValue });
    setProgressValue("");
  };

  const onCommentSubmit = async (values: { content: string }) => {
    await addComment.mutateAsync({ content: values.content });
    reset();
  };

  return (
    <div className="space-y-6 max-w-5xl">
      {/* Back */}
      <Link
        href="/work-cards"
        className="inline-flex items-center gap-1.5 text-sm text-muted-foreground hover:text-foreground transition-colors"
      >
        <ArrowLeft className="h-4 w-4" />
        Kembali ke Work Cards
      </Link>

      {/* Header card */}
      <Card>
        <CardContent className="p-6 space-y-4">
          <div className="flex flex-wrap items-start justify-between gap-4">
            <div>
              <p className="text-xs font-mono text-muted-foreground mb-1">{card.card_number}</p>
              <h1 className="text-xl font-bold">{card.title}</h1>
            </div>
            <div className="flex items-center gap-2 flex-wrap">
              <WorkCardPriorityBadge priority={card.priority} />
              <WorkCardStatusBadge status={card.status} />
              <SLAStatusBadge status={card.sla_status} />
            </div>
          </div>

          {card.description && (
            <p className="text-sm text-muted-foreground leading-relaxed">{card.description}</p>
          )}

          <Separator />

          {/* Meta grid */}
          <div className="grid grid-cols-2 md:grid-cols-4 gap-4 text-sm">
            <div>
              <p className="text-xs text-muted-foreground mb-0.5 flex items-center gap-1">
                <Calendar className="h-3 w-3" /> Mulai
              </p>
              <p className="font-medium">{formatDate(card.planned_start)}</p>
            </div>
            <div>
              <p className="text-xs text-muted-foreground mb-0.5 flex items-center gap-1">
                <Clock className="h-3 w-3" /> Deadline
              </p>
              <p className="font-medium">{formatDate(card.planned_end)}</p>
            </div>
            <div>
              <p className="text-xs text-muted-foreground mb-0.5 flex items-center gap-1">
                <User2 className="h-3 w-3" /> Ditugaskan ke
              </p>
              <p className="font-medium">{card.assignee?.full_name ?? "-"}</p>
            </div>
            <div>
              <p className="text-xs text-muted-foreground mb-0.5 flex items-center gap-1">
                <TrendingUp className="h-3 w-3" /> Progress
              </p>
              <p className="font-bold text-primary">{card.progress_pct}%</p>
            </div>
          </div>

          <Progress value={card.progress_pct} className="h-2" />
        </CardContent>
      </Card>

      <div className="grid grid-cols-1 md:grid-cols-3 gap-6">
        {/* Actions */}
        <div className="space-y-4">
          {/* Status change */}
          {allowedStatuses.length > 0 && (
            <Card>
              <CardHeader className="pb-3">
                <CardTitle className="text-sm">Ubah Status</CardTitle>
              </CardHeader>
              <CardContent className="space-y-3">
                <Select
                  value={newStatus}
                  onValueChange={(v) => setNewStatus(v as WorkCardStatus)}
                >
                  <SelectTrigger>
                    <SelectValue placeholder="Pilih status baru" />
                  </SelectTrigger>
                  <SelectContent>
                    {allowedStatuses.map((s) => (
                      <SelectItem key={s} value={s}>
                        {s === "assigned" ? "Ditugaskan"
                          : s === "in_progress" ? "Mulai Dikerjakan"
                          : s === "review" ? "Kirim ke Review"
                          : s === "done" ? "Tandai Selesai"
                          : s === "cancelled" ? "Batalkan"
                          : s}
                      </SelectItem>
                    ))}
                  </SelectContent>
                </Select>
                <Button
                  size="sm"
                  className="w-full"
                  disabled={!newStatus || changeStatus.isPending}
                  onClick={handleStatusChange}
                >
                  {changeStatus.isPending && <Loader2 className="h-3 w-3 animate-spin" />}
                  <ChevronRight className="h-3 w-3" />
                  Terapkan
                </Button>
              </CardContent>
            </Card>
          )}

          {/* Progress update */}
          <Card>
            <CardHeader className="pb-3">
              <CardTitle className="text-sm">Update Progress</CardTitle>
            </CardHeader>
            <CardContent className="space-y-3">
              <div className="space-y-1.5">
                <Label htmlFor="progress" className="text-xs">Progress (%)</Label>
                <Input
                  id="progress"
                  type="number"
                  min={0}
                  max={100}
                  placeholder="0 - 100"
                  value={progressValue}
                  onChange={(e) =>
                    setProgressValue(e.target.value === "" ? "" : Number(e.target.value))
                  }
                />
              </div>
              <Button
                size="sm"
                variant="outline"
                className="w-full"
                disabled={progressValue === "" || updateProgress.isPending}
                onClick={handleProgressUpdate}
              >
                {updateProgress.isPending && <Loader2 className="h-3 w-3 animate-spin" />}
                Update Progress
              </Button>
            </CardContent>
          </Card>

          {/* Meta info */}
          <Card>
            <CardHeader className="pb-3">
              <CardTitle className="text-sm">Informasi</CardTitle>
            </CardHeader>
            <CardContent className="space-y-2 text-xs text-muted-foreground">
              <div className="flex justify-between">
                <span>Dibuat</span>
                <span className="text-foreground">{formatDateTime(card.created_at)}</span>
              </div>
              <div className="flex justify-between">
                <span>Diperbarui</span>
                <span className="text-foreground">{timeAgo(card.updated_at)}</span>
              </div>
              {card.actual_start && (
                <div className="flex justify-between">
                  <span>Mulai Aktual</span>
                  <span className="text-foreground">{formatDate(card.actual_start)}</span>
                </div>
              )}
              {card.actual_end && (
                <div className="flex justify-between">
                  <span>Selesai Aktual</span>
                  <span className="text-foreground">{formatDate(card.actual_end)}</span>
                </div>
              )}
            </CardContent>
          </Card>
        </div>

        {/* Comments */}
        <div className="md:col-span-2">
          <Card className="h-full">
            <CardHeader className="pb-3">
              <CardTitle className="text-sm flex items-center gap-2">
                <MessageSquare className="h-4 w-4" />
                Komentar ({comments.length})
              </CardTitle>
            </CardHeader>
            <CardContent className="space-y-4">
              {/* Comment list */}
              <div className="space-y-3 max-h-80 overflow-y-auto pr-1">
                {comments.length === 0 ? (
                  <p className="text-sm text-muted-foreground text-center py-6">
                    Belum ada komentar
                  </p>
                ) : (
                  comments.map((c) => (
                    <div key={c.id} className="flex gap-3">
                      <Avatar className="h-7 w-7 shrink-0 mt-0.5">
                        <AvatarFallback className="text-[10px]">
                          {getInitials("User")}
                        </AvatarFallback>
                      </Avatar>
                      <div className="flex-1 min-w-0">
                        <div className="flex items-center gap-2 mb-1">
                          <span className="text-xs font-medium">Karyawan</span>
                          <span className="text-xs text-muted-foreground">{timeAgo(c.created_at)}</span>
                        </div>
                        <p className="text-sm text-muted-foreground leading-relaxed">{c.content}</p>
                      </div>
                    </div>
                  ))
                )}
              </div>

              <Separator />

              {/* Add comment */}
              <form onSubmit={handleSubmit(onCommentSubmit)} className="flex gap-2">
                <Textarea
                  placeholder="Tulis komentar..."
                  rows={2}
                  className="flex-1 resize-none"
                  {...register("content")}
                />
                <Button
                  type="submit"
                  size="icon"
                  disabled={isSubmitting}
                  className="shrink-0 self-end"
                >
                  {isSubmitting ? (
                    <Loader2 className="h-4 w-4 animate-spin" />
                  ) : (
                    <Send className="h-4 w-4" />
                  )}
                </Button>
              </form>
            </CardContent>
          </Card>
        </div>
      </div>
    </div>
  );
}
