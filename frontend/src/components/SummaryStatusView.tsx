"use client";

import React, { useEffect, useState } from "react";
import { motion } from "framer-motion";
import { ArrowUpRight, ClipboardCheck, Download, RefreshCw } from "lucide-react";
import { fetchCompliance } from "@/lib/api";
import type { ComplianceResponse } from "@/lib/types";
import { Badge } from "./ui/badge";
import { Button } from "./ui/button";
import { Card } from "./ui/card";
import { Input } from "./ui/input";

interface SummaryStatusViewProps {
  onOpenDealerReport: (rd: string) => void;
}

export function SummaryStatusView({ onOpenDealerReport }: SummaryStatusViewProps) {
  const [data, setData] = useState<ComplianceResponse | null>(null);
  const [region, setRegion] = useState("ALL");
  const [status, setStatus] = useState("ALL");
  const [query, setQuery] = useState("");

  const load = async () => {
    const res = await fetchCompliance({ region, status, q: query });
    setData(res);
  };

  useEffect(() => {
    load();
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [region, status, query]);

  const exportCsv = () => {
    if (!data) return;
    const rows = [
      ["Date", "Region", "Dealer", "Outlets", "Key Issues", "Suggestions", "Status"].join(","),
      ...data.items.map((r) =>
        [r.date, r.region, r.dealer, r.outlets, r.issuesCount, r.suggestionsCount, r.status].join(",")
      ),
    ];
    const blob = new Blob(["\uFEFF" + rows.join("\n")], { type: "text/csv;charset=utf-8;" });
    const a = document.createElement("a");
    a.href = URL.createObjectURL(blob);
    a.download = `CMFB_Dealer_Summary_Status.csv`;
    a.click();
  };

  const kpi = data?.kpi ?? { total: 64, completed: 0, partial: 0, missing: 0, completionRate: 0 };

  return (
    <motion.div
      initial={{ opacity: 0, y: 10 }}
      animate={{ opacity: 1, y: 0 }}
      transition={{ duration: 0.24 }}
      className="space-y-5"
    >
      <Card className="p-4 sm:p-6 space-y-5">
        <div className="flex flex-wrap items-center justify-between gap-4 border-b border-slate-100 pb-4">
          <div className="flex items-center gap-3.5">
            <div className="flex h-10 w-10 items-center justify-center rounded-xl bg-gradient-to-br from-[#006837] to-emerald-600 text-white shadow-sm">
              <ClipboardCheck className="h-5 w-5" />
            </div>
            <div>
              <h2 className="text-base font-bold text-slate-900 sm:text-lg">
                Dealer Summary Report Compliance
              </h2>
              <p className="text-xs text-slate-500">
                Tracking <strong>បញ្ហាទីផ្សារ</strong> &amp; <strong>បញ្ហាត្រូវដោះស្រាយ</strong> across all dealers
              </p>
            </div>
          </div>
          <div className="flex items-center gap-2">
            <Button variant="outline" onClick={load}>
              <RefreshCw className="h-3.5 w-3.5" />
              Refresh
            </Button>
            <Button onClick={exportCsv}>
              <Download className="h-3.5 w-3.5" />
              Export CSV
            </Button>
          </div>
        </div>

        {/* 4 Animated KPI Cards */}
        <div className="grid grid-cols-2 gap-3 lg:grid-cols-4">
          {[
            {
              label: "Total Dealers",
              value: kpi.total,
              sub: `${kpi.completionRate}% completed`,
              dot: "bg-slate-400",
              tone: "text-slate-900 border-slate-200",
            },
            {
              label: "Completed",
              value: kpi.completed,
              sub: "Both Issues & Suggestions",
              dot: "bg-emerald-500",
              tone: "text-[#006837] border-emerald-200",
            },
            {
              label: "Partial",
              value: kpi.partial,
              sub: "Missing 1 section",
              dot: "bg-amber-500",
              tone: "text-amber-600 border-amber-200",
            },
            {
              label: "Missing",
              value: kpi.missing,
              sub: "No summary submitted",
              dot: "bg-rose-500",
              tone: "text-rose-600 border-rose-200",
            },
          ].map((card, i) => (
            <motion.div
              key={card.label}
              initial={{ opacity: 0, y: 12 }}
              animate={{ opacity: 1, y: 0 }}
              transition={{ delay: i * 0.04, duration: 0.25 }}
              className={`rounded-2xl border bg-white p-4 shadow-2xs ${card.tone}`}
            >
              <div className="flex items-center justify-between text-[10.5px] font-semibold uppercase tracking-wider opacity-75">
                <span>{card.label}</span>
                <span className={`h-2 w-2 rounded-full ${card.dot}`} />
              </div>
              <div className="mt-1.5 text-2xl font-bold tabular-nums sm:text-3xl">{card.value}</div>
              <div className="mt-1.5 text-[11px] text-slate-400">{card.sub}</div>
            </motion.div>
          ))}
        </div>

        {/* Filters */}
        <div className="flex flex-wrap items-center gap-2.5">
          <Input
            value={query}
            onChange={(e) => setQuery(e.target.value)}
            placeholder="Search dealer (e.g. CA8, PKB4, RTK4)..."
            className="min-w-[200px] flex-1"
          />
          <select
            value={region}
            onChange={(e) => setRegion(e.target.value)}
            className="h-9 rounded-xl border border-slate-200 bg-slate-50 px-3 text-xs font-semibold text-slate-700 cursor-pointer"
          >
            <option value="ALL">All Regions (R1–R8)</option>
            {["R1", "R2", "R3", "R4", "R5", "R6", "R7", "R8"].map((r) => (
              <option key={r} value={r}>
                {r}
              </option>
            ))}
          </select>
          <select
            value={status}
            onChange={(e) => setStatus(e.target.value)}
            className="h-9 rounded-xl border border-slate-200 bg-slate-50 px-3 text-xs font-semibold text-slate-700 cursor-pointer"
          >
            <option value="ALL">All Statuses</option>
            <option value="MISSING">Missing Summary</option>
            <option value="PARTIAL">Partial Summary</option>
            <option value="COMPLETED">Completed</option>
          </select>
        </div>

        {/* Table */}
        <div className="overflow-x-auto rounded-2xl border border-slate-200">
          <table className="w-full border-collapse text-left text-xs">
            <thead>
              <tr className="bg-slate-900 text-[11px] font-semibold text-white">
                <th className="px-3 py-2.5">Date</th>
                <th className="px-3 py-2.5">Region</th>
                <th className="px-3 py-2.5">Dealer</th>
                <th className="px-3 py-2.5 text-center">Outlets</th>
                <th className="px-3 py-2.5 text-center">បញ្ហាទីផ្សារ</th>
                <th className="px-3 py-2.5 text-center">បញ្ហាត្រូវដោះស្រាយ</th>
                <th className="px-3 py-2.5 text-center">Status</th>
                <th className="px-3 py-2.5 text-right">Action</th>
              </tr>
            </thead>
            <tbody>
              {(data?.items ?? []).map((r) => (
                <tr
                  key={r.regionDealer}
                  className="border-b border-slate-100 hover:bg-slate-50/90 transition-colors"
                >
                  <td className="px-3 py-2.5 font-mono text-[11px] text-slate-500">{r.date}</td>
                  <td className="px-3 py-2.5 font-semibold text-slate-600">{r.region}</td>
                  <td className="px-3 py-2.5 font-bold text-slate-900">{r.dealer}</td>
                  <td className="px-3 py-2.5 text-center font-semibold text-slate-700 tabular-nums">
                    {r.outlets}
                  </td>
                  <td className="px-3 py-2.5 text-center tabular-nums">
                    <Badge tone={r.hasIssues ? "emerald" : "rose"}>{r.issuesCount}</Badge>
                  </td>
                  <td className="px-3 py-2.5 text-center tabular-nums">
                    <Badge tone={r.hasSuggestions ? "emerald" : "rose"}>{r.suggestionsCount}</Badge>
                  </td>
                  <td className="px-3 py-2.5 text-center">
                    <Badge
                      tone={
                        r.status === "COMPLETED"
                          ? "emerald"
                          : r.status === "PARTIAL"
                            ? "amber"
                            : "rose"
                      }
                    >
                      <span
                        className={`h-1.5 w-1.5 rounded-full ${
                          r.status === "COMPLETED"
                            ? "bg-emerald-500"
                            : r.status === "PARTIAL"
                              ? "bg-amber-500"
                              : "bg-rose-500"
                        }`}
                      />
                      {r.status === "COMPLETED"
                        ? "Completed"
                        : r.status === "PARTIAL"
                          ? "Partial"
                          : "Missing"}
                    </Badge>
                  </td>
                  <td className="px-3 py-2.5 text-right">
                    <Button
                      variant="outline"
                      size="sm"
                      onClick={() => onOpenDealerReport(r.regionDealer)}
                    >
                      Open Report
                      <ArrowUpRight className="h-3 w-3" />
                    </Button>
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      </Card>
    </motion.div>
  );
}
