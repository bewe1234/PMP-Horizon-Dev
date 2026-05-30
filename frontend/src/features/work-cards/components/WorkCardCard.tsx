"use client";

import Link from "next/link";
import { Calendar, User2, TrendingUp } from "lucide-react";
import { Card, CardContent } from "@/components/ui/card";
import { Progress } from "@/components/ui/progress";
import { WorkCardStatusBadge, WorkCardPriorityBadge, SLAStatusBadge } from "./StatusBadge";
import { formatDate } from "@/lib/utils";
import type { WorkCardResponse } from "@/types/api";

interface WorkCardCardProps {
  card: WorkCardResponse;
}

export function WorkCardCard({ card }: WorkCardCardProps) {
  return (
    <Link href={`/work-cards/${card.id}`}>
      <Card className="group hover:shadow-md hover:border-primary/30 transition-all duration-200 cursor-pointer h-full">
        <CardContent className="p-5 space-y-4">
          {/* Header row */}
          <div className="flex items-start justify-between gap-2">
            <div className="flex-1 min-w-0">
              <p className="text-xs text-muted-foreground font-mono mb-1">{card.card_number}</p>
              <h3 className="font-semibold text-sm leading-snug group-hover:text-primary transition-colors line-clamp-2">
                {card.title}
              </h3>
            </div>
            <WorkCardPriorityBadge priority={card.priority} />
          </div>

          {/* Status row */}
          <div className="flex items-center gap-2 flex-wrap">
            <WorkCardStatusBadge status={card.status} />
            <SLAStatusBadge status={card.sla_status} />
          </div>

          {/* Progress */}
          <div className="space-y-1.5">
            <div className="flex justify-between items-center text-xs text-muted-foreground">
              <span className="flex items-center gap-1">
                <TrendingUp className="h-3 w-3" />
                Progress
              </span>
              <span className="font-medium text-foreground">{card.progress_pct}%</span>
            </div>
            <Progress value={card.progress_pct} className="h-1.5" />
          </div>

          {/* Footer */}
          <div className="flex items-center justify-between text-xs text-muted-foreground pt-1 border-t">
            <span className="flex items-center gap-1">
              <Calendar className="h-3 w-3" />
              {formatDate(card.planned_end)}
            </span>
            {card.assignee && (
              <span className="flex items-center gap-1">
                <User2 className="h-3 w-3" />
                {card.assignee.full_name.split(" ")[0]}
              </span>
            )}
          </div>
        </CardContent>
      </Card>
    </Link>
  );
}
