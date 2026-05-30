"use client";

import { useForm } from "react-hook-form";
import { zodResolver } from "@hookform/resolvers/zod";
import { z } from "zod";
import { Loader2 } from "lucide-react";

import { Button } from "@/components/ui/button";
import { Input } from "@/components/ui/input";
import { Label } from "@/components/ui/label";
import { Textarea } from "@/components/ui/textarea";
import {
  Select,
  SelectContent,
  SelectItem,
  SelectTrigger,
  SelectValue,
} from "@/components/ui/select";
import type { WorkCardCreate, WorkCardPriority } from "@/types/api";

const schema = z
  .object({
    title: z.string().min(3, "Minimal 3 karakter").max(300),
    description: z.string().optional(),
    priority: z.enum(["critical", "high", "medium", "low"] as const),
    planned_start: z.string().min(1, "Wajib diisi"),
    planned_end: z.string().min(1, "Wajib diisi"),
    output_description: z.string().optional(),
  })
  .refine((d) => new Date(d.planned_end) > new Date(d.planned_start), {
    message: "Deadline harus setelah tanggal mulai",
    path: ["planned_end"],
  });

type FormValues = z.infer<typeof schema>;

interface WorkCardFormProps {
  onSubmit: (data: WorkCardCreate) => void;
  isLoading?: boolean;
  onCancel?: () => void;
}

export function WorkCardForm({ onSubmit, isLoading, onCancel }: WorkCardFormProps) {
  const {
    register,
    handleSubmit,
    setValue,
    formState: { errors },
  } = useForm<FormValues>({
    resolver: zodResolver(schema),
    defaultValues: { priority: "medium" },
  });

  const handleFormSubmit = (values: FormValues) => {
    const toISO = (d: string) => new Date(d).toISOString();
    onSubmit({
      ...values,
      planned_start: toISO(values.planned_start),
      planned_end: toISO(values.planned_end),
    });
  };

  return (
    <form onSubmit={handleSubmit(handleFormSubmit)} className="space-y-4">
      <div className="space-y-1.5">
        <Label htmlFor="title">Judul Work Card *</Label>
        <Input id="title" placeholder="Judul pekerjaan..." {...register("title")} />
        {errors.title && <p className="text-xs text-red-500">{errors.title.message}</p>}
      </div>

      <div className="space-y-1.5">
        <Label htmlFor="description">Deskripsi</Label>
        <Textarea
          id="description"
          placeholder="Deskripsi detail pekerjaan..."
          rows={3}
          {...register("description")}
        />
      </div>

      <div className="space-y-1.5">
        <Label>Prioritas *</Label>
        <Select
          defaultValue="medium"
          onValueChange={(v) => setValue("priority", v as WorkCardPriority)}
        >
          <SelectTrigger>
            <SelectValue placeholder="Pilih prioritas" />
          </SelectTrigger>
          <SelectContent>
            <SelectItem value="critical">Kritis</SelectItem>
            <SelectItem value="high">Tinggi</SelectItem>
            <SelectItem value="medium">Sedang</SelectItem>
            <SelectItem value="low">Rendah</SelectItem>
          </SelectContent>
        </Select>
        {errors.priority && <p className="text-xs text-red-500">{errors.priority.message}</p>}
      </div>

      <div className="grid grid-cols-2 gap-4">
        <div className="space-y-1.5">
          <Label htmlFor="planned_start">Tanggal Mulai *</Label>
          <Input id="planned_start" type="datetime-local" {...register("planned_start")} />
          {errors.planned_start && (
            <p className="text-xs text-red-500">{errors.planned_start.message}</p>
          )}
        </div>
        <div className="space-y-1.5">
          <Label htmlFor="planned_end">Deadline *</Label>
          <Input id="planned_end" type="datetime-local" {...register("planned_end")} />
          {errors.planned_end && (
            <p className="text-xs text-red-500">{errors.planned_end.message}</p>
          )}
        </div>
      </div>

      <div className="space-y-1.5">
        <Label htmlFor="output_description">Deskripsi Output</Label>
        <Textarea
          id="output_description"
          placeholder="Deskripsi output yang diharapkan..."
          rows={2}
          {...register("output_description")}
        />
      </div>

      <div className="flex justify-end gap-2 pt-2">
        {onCancel && (
          <Button type="button" variant="outline" onClick={onCancel}>
            Batal
          </Button>
        )}
        <Button type="submit" disabled={isLoading}>
          {isLoading && <Loader2 className="h-4 w-4 animate-spin" />}
          Simpan
        </Button>
      </div>
    </form>
  );
}
