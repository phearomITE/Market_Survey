"use client";

import React from "react";
import {
  BarChart3,
  ClipboardCheck,
  Clock,
  Map,
  PlusCircle,
  ShieldCheck,
  User,
} from "lucide-react";
import type { TabId, UserSession } from "@/lib/types";
import { cn } from "@/lib/utils";

interface NavbarProps {
  session: UserSession;
  activeTab: TabId;
  onSelectTab: (tab: TabId) => void;
  historyCount: number;
}

const TAB_META: Record<
  TabId,
  { label: string; icon: React.ComponentType<{ className?: string }>; live?: boolean }
> = {
  report: { label: "Generate Report", icon: BarChart3 },
  map: { label: "Map Dashboard", icon: Map, live: true },
  summary: { label: "Summary Status", icon: ClipboardCheck },
  new: { label: "New Survey", icon: PlusCircle },
  history: { label: "Submission History", icon: Clock },
};

export function Navbar({ session, activeTab, onSelectTab, historyCount }: NavbarProps) {
  return (
    <header className="sticky top-0 z-40 border-b border-slate-200/90 bg-white/92 backdrop-blur-xl">
      <div className="h-[2.5px] w-full bg-gradient-to-r from-[#006837] via-emerald-500 to-emerald-700" />
      <div className="mx-auto max-w-7xl px-4 sm:px-6">
        <div className="flex h-14 items-center justify-between gap-3">
          <div className="flex items-center gap-3 min-w-0">
            <div className="flex h-9 w-9 shrink-0 items-center justify-center rounded-xl bg-gradient-to-br from-[#006837] to-emerald-600 text-xs font-extrabold text-white shadow-sm">
              CM
            </div>
            <div className="min-w-0">
              <h1 className="truncate text-sm font-bold tracking-tight text-slate-900 sm:text-base">
                CMFB Market Survey
              </h1>
              <p className="truncate text-[11px] text-slate-500">
                {session.isAdmin
                  ? "Executive Market Intelligence Admin"
                  : "General Trade (GT) Field Survey Tool"}
              </p>
            </div>
          </div>

          <div className="flex items-center gap-2 shrink-0">
            <span className="inline-flex items-center gap-1.5 rounded-full border border-emerald-200 bg-emerald-50 px-2.5 py-1 text-[11px] font-semibold text-[#006837]">
              <span className="h-1.5 w-1.5 rounded-full bg-emerald-500 animate-pulse" />
              Online
            </span>
            <span className="inline-flex items-center gap-1.5 rounded-full border border-slate-200 bg-white px-2.5 py-1 text-[11px] font-semibold text-slate-700">
              {session.isAdmin ? (
                <ShieldCheck className="h-3.5 w-3.5 text-[#006837]" />
              ) : (
                <User className="h-3.5 w-3.5 text-slate-500" />
              )}
              <span>
                {session.username
                  ? `@${session.username}`
                  : session.userId
                    ? `ID: ${session.userId}`
                    : "Field Rep"}
              </span>
            </span>
          </div>
        </div>

        {/* Segmented Executive Navigation Bar */}
        <div className="flex items-center overflow-x-auto pb-2.5 pt-1">
          <nav className="inline-flex items-center gap-1 rounded-2xl border border-slate-200/90 bg-slate-100/75 p-1">
            {session.allowedTabs.map((id) => {
              const meta = TAB_META[id];
              const Icon = meta.icon;
              const active = activeTab === id;
              return (
                <button
                  key={id}
                  type="button"
                  onClick={() => onSelectTab(id)}
                  className={cn(
                    "inline-flex items-center gap-1.5 whitespace-nowrap rounded-xl px-3.5 py-1.5 text-xs font-semibold transition-all cursor-pointer",
                    active
                      ? "bg-gradient-to-br from-[#006837] to-emerald-600 text-white shadow-sm"
                      : "text-slate-600 hover:bg-white hover:text-slate-900"
                  )}
                >
                  <Icon className="h-3.5 w-3.5 shrink-0" />
                  <span>{meta.label}</span>
                  {meta.live && (
                    <span
                      className={cn(
                        "inline-flex items-center gap-1 rounded-full px-1.5 py-0.5 text-[9px] font-bold",
                        active
                          ? "bg-white/20 text-white"
                          : "bg-emerald-100 text-[#006837]"
                      )}
                    >
                      <span className="h-1.5 w-1.5 rounded-full bg-emerald-400 animate-pulse" />
                      LIVE
                    </span>
                  )}
                  {id === "history" && (
                    <span
                      className={cn(
                        "inline-flex h-4 min-w-4 items-center justify-center rounded-full px-1 text-[10px] font-bold tabular-nums",
                        active
                          ? "bg-white/20 text-white"
                          : "bg-[#006837] text-white"
                      )}
                    >
                      {historyCount}
                    </span>
                  )}
                </button>
              );
            })}
          </nav>
        </div>
      </div>
    </header>
  );
}
