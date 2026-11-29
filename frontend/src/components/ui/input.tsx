import * as React from "react";
import { cn } from "@/lib/utils";

export const Input = React.forwardRef<
  HTMLInputElement,
  React.InputHTMLAttributes<HTMLInputElement>
>(({ className, ...props }, ref) => (
  <input
    ref={ref}
    className={cn(
      "h-9 w-full rounded-xl border border-slate-200 bg-slate-50/70 px-3 text-xs font-medium text-slate-900 placeholder:text-slate-400 transition-colors focus:border-[#006837] focus:bg-white focus:outline-none focus:ring-2 focus:ring-[#006837]/15",
      className
    )}
    {...props}
  />
));
Input.displayName = "Input";
