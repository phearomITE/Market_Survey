import * as React from "react";
import { cn } from "@/lib/utils";

interface BadgeProps extends React.HTMLAttributes<HTMLSpanElement> {
  tone?: "emerald" | "amber" | "rose" | "slate";
}

const tones = {
  emerald: "bg-emerald-50 text-[#006837] border-emerald-200/80",
  amber: "bg-amber-50 text-amber-700 border-amber-200/80",
  rose: "bg-rose-50 text-rose-700 border-rose-200/80",
  slate: "bg-slate-100 text-slate-600 border-slate-200/80",
};

export function Badge({ className, tone = "slate", ...props }: BadgeProps) {
  return (
    <span
      className={cn(
        "inline-flex items-center gap-1.5 rounded-full border px-2.5 py-0.5 text-[10.5px] font-semibold",
        tones[tone],
        className
      )}
      {...props}
    />
  );
}
