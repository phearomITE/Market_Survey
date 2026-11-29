"use client";

import React, { useEffect, useState } from "react";
import { motion } from "framer-motion";
import {
  Check,
  Download,
  FileSpreadsheet,
  Pencil,
  Plus,
  RefreshCw,
  RotateCcw,
  SlidersHorizontal,
  Trash2,
} from "lucide-react";
import {
  fetchDealerReport,
  getExcelExportUrl,
  resetDealerMoveOverrides,
  updateReportOverride,
} from "@/lib/api";
import type { DealerOption, DealerReport, OwnProductSpec, ReportTableRow } from "@/lib/types";
import { Button } from "./ui/button";
import { Card } from "./ui/card";
import { Input } from "./ui/input";

interface GenerateReportViewProps {
  selectedDealer: string;
  onSelectDealer: (rd: string) => void;
  dealers: DealerOption[];
  ownProducts: OwnProductSpec[];
}

export function GenerateReportView({
  selectedDealer,
  onSelectDealer,
  dealers,
  ownProducts,
}: GenerateReportViewProps) {
  const [report, setReport] = useState<DealerReport | null>(null);
  const [loading, setLoading] = useState(true);
  const [editingLoc, setEditingLoc] = useState(false);
  const [locDraft, setLocDraft] = useState("");
  const [editingMove, setEditingMove] = useState(false);
  const [pickerOpen, setPickerOpen] = useState(false);
  const [pickerQuery, setPickerQuery] = useState("");
  const [editingNote, setEditingNote] = useState<{
    kind: "issues" | "suggestions" | null;
    idx: number;
    draft: string;
  }>({ kind: null, idx: -1, draft: "" });

  const load = async (rd = selectedDealer) => {
    setLoading(true);
    try {
      const data = await fetchDealerReport(rd);
      setReport(data);
      setLocDraft(data.location);
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    load(selectedDealer);
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [selectedDealer]);

  const handleSaveLocation = async () => {
    if (!report) return;
    const res = await updateReportOverride(report.regionDealer, {
      location: locDraft.trim(),
    });
    setReport(res.report);
    setEditingLoc(false);
  };

  const handleMoveChange = async (skuLabel: string, rawVal: string) => {
    if (!report) return;
    const v = rawVal.trim();
    const num = v === "" ? null : Math.max(0, Math.min(10, Number(v)));
    const res = await updateReportOverride(report.regionDealer, {
      move_overrides: { [skuLabel]: Number.isNaN(num) ? null : num },
    });
    setReport(res.report);
  };

  const handleResetMoves = async () => {
    if (!report) return;
    const res = await resetDealerMoveOverrides(report.regionDealer);
    setReport(res.report);
    setEditingMove(false);
  };

  const handleToggleCompProduct = async (prodName: string) => {
    if (!report) return;
    const current = report.comparisons.map((c) => c.own);
    const exists = current.some((x) => x.toLowerCase() === prodName.toLowerCase());
    let next = current;
    if (exists) {
      if (current.length <= 1) return;
      next = current.filter((x) => x.toLowerCase() !== prodName.toLowerCase());
    } else {
      next = [...current, prodName];
    }
    const res = await updateReportOverride(report.regionDealer, {
      comparison_own_products: next,
    });
    setReport(res.report);
  };

  const handleDeleteCompRow = async (idx: number) => {
    if (!report || report.comparisons.length <= 1) return;
    const next = report.comparisons.filter((_, i) => i !== idx).map((c) => c.own);
    const res = await updateReportOverride(report.regionDealer, {
      comparison_own_products: next,
    });
    setReport(res.report);
  };

  const saveNotes = async (kind: "issues" | "suggestions", nextList: string[]) => {
    if (!report) return;
    const res = await updateReportOverride(report.regionDealer, { [kind]: nextList });
    setReport(res.report);
    setEditingNote({ kind: null, idx: -1, draft: "" });
  };

  const renderSkuTable = (rows: ReportTableRow[]) => (
    <div className="overflow-hidden rounded-xl border border-slate-200 bg-white">
      <div className="flex items-center justify-between gap-2 bg-[#0d6832] px-3 py-1.5 text-[11px] font-bold text-white">
        <span>Summary Performance By Product</span>
        <div className="inline-flex items-center gap-1">
          <button
            type="button"
            onClick={() => setEditingMove((v) => !v)}
            className="inline-flex items-center gap-1 rounded-md bg-white/15 px-2 py-0.5 text-[10px] font-semibold text-white hover:bg-white/25 cursor-pointer"
          >
            {editingMove ? (
              <>
                <Check className="h-3 w-3" /> Done
              </>
            ) : (
              <>
                <Pencil className="h-3 w-3" /> Edit Move /10
              </>
            )}
          </button>
          {editingMove && (
            <button
              type="button"
              onClick={handleResetMoves}
              title="Reset Move /10 edits"
              className="inline-flex items-center rounded-md bg-white/15 p-1 text-white hover:bg-rose-500/80 cursor-pointer"
            >
              <RotateCcw className="h-3 w-3" />
            </button>
          )}
        </div>
      </div>
      <div className="overflow-x-auto">
        <table className="w-full border-collapse text-[10.5px]">
          <thead>
            <tr className="border-b border-slate-200 bg-slate-50 text-slate-500">
              <th className="px-2 py-1.5 text-left font-semibold">Product</th>
              <th className="px-1 py-1.5 text-center font-semibold">Own</th>
              <th className="px-1 py-1.5 text-center font-semibold">BBE</th>
              <th className="px-1 py-1.5 text-center font-semibold">WS</th>
              <th className="px-1 py-1.5 text-center font-semibold">Drk</th>
              <th className="px-1 py-1.5 text-center font-semibold">Wet</th>
              <th className="px-1 py-1.5 text-center font-semibold">Trl</th>
              <th className="px-1 py-1.5 text-center font-semibold">Avail</th>
              <th className="px-1 py-1.5 text-center font-semibold">%</th>
              <th className="px-1 py-1.5 text-center font-semibold">Move /10</th>
              <th className="px-1 py-1.5 text-center font-semibold">NCP</th>
            </tr>
          </thead>
          <tbody>
            {rows.map((r, i) => {
              if (r.type === "section") {
                return (
                  <tr key={`sec-${i}`} className="bg-emerald-50/70">
                    <td
                      colSpan={11}
                      className="px-2 py-1 text-[10px] font-bold tracking-wide text-[#006837]"
                    >
                      {r.title}
                    </td>
                  </tr>
                );
              }
              const pctInt = Math.round(r.pct * 100);
              return (
                <tr
                  key={r.label}
                  className="border-b border-slate-100 hover:bg-slate-50/80 transition-colors"
                >
                  <td className="px-2 py-1 font-medium text-slate-800 whitespace-nowrap">
                    {r.label}
                  </td>
                  <td
                    className={`px-1 py-1 text-center font-semibold ${
                      r.ownership === "Own" ? "text-[#006837]" : "text-slate-400"
                    }`}
                  >
                    {r.ownership === "Own" ? "Own" : "Comp"}
                  </td>
                  <td className="px-1 py-1 text-center text-slate-500 tabular-nums">{r.bbe}</td>
                  <td className="px-1 py-1 text-center text-slate-700 tabular-nums">{r.c1}</td>
                  <td className="px-1 py-1 text-center text-slate-700 tabular-nums">{r.c2}</td>
                  <td className="px-1 py-1 text-center text-slate-700 tabular-nums">{r.c3}</td>
                  <td className="px-1 py-1 text-center text-slate-700 tabular-nums">{r.c4}</td>
                  <td className="px-1 py-1 text-center text-slate-600 tabular-nums whitespace-nowrap">
                    {r.avail}/{report?.totalOutlets ?? 0}
                  </td>
                  <td className="px-1 py-1 text-center font-semibold text-slate-800 tabular-nums">
                    {pctInt}%
                  </td>
                  <td className="px-1 py-1 text-center tabular-nums">
                    {editingMove ? (
                      <input
                        type="number"
                        min={0}
                        max={10}
                        defaultValue={r.move ?? ""}
                        placeholder="—"
                        onBlur={(e) => handleMoveChange(r.label, e.target.value)}
                        onKeyDown={(e) => {
                          if (e.key === "Enter") {
                            handleMoveChange(r.label, (e.target as HTMLInputElement).value);
                          }
                        }}
                        className="w-10 rounded-md border border-emerald-400 bg-white px-1 py-0.5 text-center text-[10.5px] font-bold text-slate-900 focus:border-[#006837] focus:outline-none"
                      />
                    ) : (
                      <span
                        className={`inline-block min-w-[24px] rounded px-1.5 py-0.5 font-bold ${
                          r.move === null
                            ? "text-slate-400"
                            : r.move >= 8
                              ? "bg-emerald-50 text-[#006837]"
                              : r.move >= 5
                                ? "bg-amber-50 text-amber-700"
                                : "bg-rose-50 text-rose-700"
                        }`}
                      >
                        {r.move ?? "—"}
                      </span>
                    )}
                  </td>
                  <td className="px-1 py-1 text-center text-slate-600 tabular-nums">{r.ncp}</td>
                </tr>
              );
            })}
          </tbody>
        </table>
      </div>
    </div>
  );

  if (loading && !report) {
    return (
      <Card className="p-10 text-center text-xs text-slate-500">
        Loading Market Improvement Report...
      </Card>
    );
  }
  if (!report) return null;

  const totalType = Object.values(report.outletTypes).reduce((a, b) => a + b, 0) || 1;
  const typeColors: Record<string, string> = {
    Wholesale: "#15803d",
    "Drink Shop": "#dc2626",
    "Wet Market": "#eab308",
    Trolley: "#2563eb",
  };

  return (
    <motion.div
      initial={{ opacity: 0, y: 10 }}
      animate={{ opacity: 1, y: 0 }}
      transition={{ duration: 0.24 }}
      className="space-y-4"
    >
      {/* Top Toolbar */}
      <Card className="p-4 sm:p-5 space-y-3.5">
        <div className="flex flex-wrap items-center justify-between gap-3">
          <div className="flex items-center gap-3">
            <div className="flex h-10 w-10 items-center justify-center rounded-xl bg-gradient-to-br from-[#006837] to-emerald-600 text-white shadow-sm">
              <FileSpreadsheet className="h-5 w-5" />
            </div>
            <div>
              <h2 className="text-sm font-bold text-slate-900 sm:text-base">
                Generate Market Improvement Report
              </h2>
              <p className="text-xs text-slate-500">
                2-column executive summary, Move /10 inline editor, CMFB Movement &amp; Khmer notes
              </p>
            </div>
          </div>

          <div className="flex flex-wrap items-center gap-2">
            <Button variant="outline" onClick={() => load(selectedDealer)}>
              <RefreshCw className="h-3.5 w-3.5" />
              Refresh
            </Button>
            <a
              href={getExcelExportUrl(report.regionDealer)}
              className="inline-flex h-9 items-center gap-1.5 rounded-xl bg-[#006837] px-3.5 text-xs font-semibold text-white shadow-sm hover:bg-[#00552d]"
            >
              <Download className="h-3.5 w-3.5" />
              Download Excel (.xlsx)
            </a>
          </div>
        </div>

        <div className="flex flex-wrap items-center gap-2.5 border-t border-slate-100 pt-3">
          <label className="text-[11px] font-semibold text-slate-500">Dealer:</label>
          <select
            value={selectedDealer}
            onChange={(e) => onSelectDealer(e.target.value)}
            className="h-9 rounded-xl border border-slate-200 bg-slate-50 px-3 text-xs font-semibold text-slate-800 focus:border-[#006837] focus:bg-white focus:outline-none cursor-pointer"
          >
            <option value="ALL">All Cambodia (787 Outlets • {dealers.length} Dealers)</option>
            {dealers.map((d) => (
              <option key={d.rd} value={d.rd}>
                {d.rd} ({d.count} Outlets)
              </option>
            ))}
          </select>
        </div>
      </Card>

      {/* Executive Report Sheet */}
      <Card className="p-4 sm:p-5 space-y-4">
        {/* Green Banner + Editable Location of Visit */}
        <div className="rounded-xl bg-[#0d6832] px-4 py-3 text-white">
          <div className="flex flex-wrap items-center gap-2 text-sm font-bold">
            <span>Market Improvement Report: {report.regionDealer}</span>
            <span className="opacity-50">|</span>
            <span>Location of Visit:</span>
            {editingLoc ? (
              <span className="inline-flex items-center gap-1.5">
                <input
                  value={locDraft}
                  onChange={(e) => setLocDraft(e.target.value)}
                  onKeyDown={(e) => e.key === "Enter" && handleSaveLocation()}
                  className="rounded-lg bg-white px-2.5 py-0.5 text-xs font-semibold text-slate-900 min-w-[200px]"
                />
                <button
                  type="button"
                  onClick={handleSaveLocation}
                  className="rounded-lg bg-emerald-400 p-1 text-slate-950 cursor-pointer"
                >
                  <Check className="h-3.5 w-3.5" />
                </button>
              </span>
            ) : (
              <span className="inline-flex items-center gap-1.5">
                <span>{report.location}</span>
                <button
                  type="button"
                  onClick={() => {
                    setLocDraft(report.location);
                    setEditingLoc(true);
                  }}
                  title="Edit Location of Visit"
                  className="rounded-md bg-white/15 p-1 hover:bg-white/25 cursor-pointer"
                >
                  <Pencil className="h-3 w-3" />
                </button>
              </span>
            )}
          </div>
          <div className="mt-1 flex flex-wrap gap-4 text-[11px] text-emerald-100">
            <span>Report date: <strong>{report.reportDate}</strong></span>
            <span>Report type: <strong>{report.reportType}</strong></span>
            <span>Group: <strong>{report.group}</strong></span>
            <span>Members: <strong>{report.members}</strong></span>
          </div>
        </div>

        {/* Outlet Types + CMFB vs Competitor Movement */}
        <div className="grid grid-cols-1 gap-4 lg:grid-cols-2">
          <div className="rounded-xl border border-slate-200 p-3.5">
            <div className="mb-3 text-xs font-bold text-[#0d6832]">Outlet Visit By Outlet Type</div>
            <div className="flex flex-wrap items-center gap-6">
              <div className="flex h-24 w-24 items-center justify-center rounded-full border-[10px] border-[#006837] bg-slate-50 text-xl font-extrabold text-slate-900 tabular-nums">
                {report.totalOutlets}
              </div>
              <div className="space-y-1.5 text-xs">
                {Object.entries(report.outletTypes).map(([name, val]) => (
                  <div key={name} className="flex items-center gap-2">
                    <span
                      className="h-2.5 w-2.5 rounded-sm shrink-0"
                      style={{ backgroundColor: typeColors[name] || "#64748b" }}
                    />
                    <span className="font-semibold text-slate-700">{name}:</span>
                    <span className="font-bold text-slate-900 tabular-nums">
                      {val} ({Math.round((val / totalType) * 100)}%)
                    </span>
                  </div>
                ))}
              </div>
            </div>
          </div>

          <div className="rounded-xl border border-slate-200 p-3.5">
            <div className="relative mb-2 flex items-center justify-between gap-2">
              <span className="text-xs font-bold text-[#0d6832]">
                CMFB vs Competitor Product Movement
              </span>
              <Button
                variant="soft"
                size="sm"
                onClick={() => setPickerOpen((v) => !v)}
              >
                <SlidersHorizontal className="h-3 w-3" />
                Filter Own Products
              </Button>
              {pickerOpen && (
                <div className="absolute right-0 top-full z-30 mt-1.5 w-64 rounded-2xl border border-slate-200 bg-white p-2.5 shadow-xl">
                  <Input
                    value={pickerQuery}
                    onChange={(e) => setPickerQuery(e.target.value)}
                    placeholder="Search CMFB Own product..."
                    className="mb-2 h-8 text-[11px]"
                  />
                  <div className="max-h-52 space-y-0.5 overflow-y-auto">
                    {ownProducts
                      .filter(
                        (p) =>
                          !pickerQuery ||
                          p.cmfb.toLowerCase().includes(pickerQuery.toLowerCase())
                      )
                      .map((p) => {
                        const checked = report.comparisons.some(
                          (c) => c.own.toLowerCase() === p.cmfb.toLowerCase()
                        );
                        return (
                          <label
                            key={p.cmfb}
                            className="flex items-center justify-between gap-2 rounded-lg px-2 py-1 text-[11px] hover:bg-slate-50 cursor-pointer"
                          >
                            <span className="flex items-center gap-2">
                              <input
                                type="checkbox"
                                checked={checked}
                                onChange={() => handleToggleCompProduct(p.cmfb)}
                                className="accent-[#006837]"
                              />
                              <span className={checked ? "font-bold text-[#006837]" : "text-slate-700"}>
                                {p.cmfb}
                              </span>
                            </span>
                            <span className="text-[9.5px] text-slate-400">{p.cat}</span>
                          </label>
                        );
                      })}
                  </div>
                </div>
              )}
            </div>
            <table className="w-full border-collapse text-xs">
              <thead>
                <tr className="bg-[#0d6832] text-[10.5px] text-white">
                  <th className="px-2 py-1.5 text-left">CMFB</th>
                  <th className="px-2 py-1.5 text-center">Movement</th>
                  <th className="px-2 py-1.5 text-center">Competitor</th>
                  <th className="px-2 py-1.5 text-center">Outlet* Win</th>
                </tr>
              </thead>
              <tbody>
                {report.comparisons.map((c, idx) => (
                  <tr key={c.own} className="border-b border-slate-100 text-[11px]">
                    <td className="px-2 py-1.5 font-semibold text-slate-800">{c.own}</td>
                    <td className="px-2 py-1.5 text-center font-bold tabular-nums">
                      <span
                        className={
                          c.ownMove !== null && c.compMove !== null && c.ownMove >= c.compMove
                            ? "text-[#006837]"
                            : "text-rose-600"
                        }
                      >
                        {c.ownMove ?? "—"}
                      </span>
                      <span className="mx-1 text-slate-400">:</span>
                      <span className="text-slate-700">{c.compMove ?? "—"}</span>
                    </td>
                    <td className="px-2 py-1.5 text-center text-slate-600">{c.comp}</td>
                    <td className="px-2 py-1.5 text-center font-bold text-slate-800 tabular-nums">
                      <span>{c.win}</span>
                      <button
                        type="button"
                        onClick={() => handleDeleteCompRow(idx)}
                        title="Delete Row"
                        className="ml-2 inline-flex rounded p-1 text-slate-400 hover:bg-rose-50 hover:text-rose-600 cursor-pointer"
                      >
                        <Trash2 className="h-3 w-3" />
                      </button>
                    </td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        </div>

        {/* 2-Column Summary Performance By Product */}
        <div className="grid grid-cols-1 gap-4 xl:grid-cols-2">
          {renderSkuTable(report.leftRows)}
          {renderSkuTable(report.rightRows)}
        </div>

        {/* Bottom 3 Summary Cards: Weekly Don't / No Compromise + Editable Khmer Issues & Suggestions */}
        <div className="grid grid-cols-1 gap-3 md:grid-cols-3">
          <div
            className={`overflow-hidden rounded-xl border bg-slate-50/50 ${
              report.dontTitle === "Don't" ? "border-rose-300" : "border-emerald-200"
            }`}
          >
            <div
              className={`px-3 py-1.5 text-xs font-bold ${
                report.dontTitle === "Don't"
                  ? "bg-rose-600 text-white text-center"
                  : "bg-emerald-100 text-[#006837]"
              }`}
            >
              {report.dontTitle}
            </div>
            <div className="space-y-1 p-3 text-[11px] leading-relaxed text-slate-700">
              {report.dontRules.map((line, i) => (
                <div key={i}>{line}</div>
              ))}
            </div>
          </div>

          {(["issues", "suggestions"] as const).map((kind) => {
            const title = kind === "issues" ? "បញ្ហាទីផ្សារ" : "បញ្ហាត្រូវដោះស្រាយ";
            const items = report[kind];
            return (
              <div
                key={kind}
                className="overflow-hidden rounded-xl border border-emerald-200 bg-slate-50/50"
              >
                <div className="flex items-center justify-between bg-emerald-100 px-3 py-1.5 text-xs font-bold text-[#006837]">
                  <span>{title}</span>
                  <button
                    type="button"
                    onClick={() => {
                      const clean = items.filter((x) => x !== "—");
                      const next = [...clean, ""];
                      setEditingNote({ kind, idx: next.length - 1, draft: "" });
                    }}
                    className="inline-flex items-center gap-0.5 rounded-md bg-white px-2 py-0.5 text-[10px] font-bold text-[#006837] border border-emerald-300 cursor-pointer"
                  >
                    <Plus className="h-3 w-3" /> Add
                  </button>
                </div>
                <div className="space-y-1.5 p-3 text-[11px] leading-relaxed text-slate-700">
                  {items.map((line, idx) =>
                    editingNote.kind === kind && editingNote.idx === idx ? (
                      <div key={idx} className="flex items-center gap-1">
                        <input
                          value={editingNote.draft}
                          onChange={(e) =>
                            setEditingNote({ ...editingNote, draft: e.target.value })
                          }
                          onKeyDown={(e) => {
                            if (e.key === "Enter") {
                              const next = [...items];
                              next[idx] = editingNote.draft;
                              saveNotes(kind, next.filter(Boolean));
                            }
                          }}
                          className="flex-1 rounded-md border border-emerald-400 bg-white px-2 py-1 text-[11px]"
                        />
                        <button
                          type="button"
                          onClick={() => {
                            const next = [...items];
                            next[idx] = editingNote.draft;
                            saveNotes(kind, next.filter(Boolean));
                          }}
                          className="rounded-md bg-[#006837] p-1 text-white cursor-pointer"
                        >
                          <Check className="h-3 w-3" />
                        </button>
                      </div>
                    ) : (
                      <div key={idx} className="group flex items-start justify-between gap-2">
                        <span>{line}</span>
                        <span className="inline-flex shrink-0 items-center gap-0.5 opacity-60 group-hover:opacity-100">
                          <button
                            type="button"
                            onClick={() =>
                              setEditingNote({ kind, idx, draft: line })
                            }
                            className="rounded p-1 hover:bg-emerald-100 text-slate-500 hover:text-[#006837] cursor-pointer"
                          >
                            <Pencil className="h-3 w-3" />
                          </button>
                          <button
                            type="button"
                            onClick={() =>
                              saveNotes(
                                kind,
                                items.filter((_, i) => i !== idx)
                              )
                            }
                            className="rounded p-1 hover:bg-rose-100 text-slate-500 hover:text-rose-600 cursor-pointer"
                          >
                            <Trash2 className="h-3 w-3" />
                          </button>
                        </span>
                      </div>
                    )
                  )}
                  {editingNote.kind === kind && editingNote.idx >= items.length && (
                    <div className="flex items-center gap-1">
                      <input
                        autoFocus
                        value={editingNote.draft}
                        onChange={(e) =>
                          setEditingNote({ ...editingNote, draft: e.target.value })
                        }
                        placeholder="Write 1 clear sentence..."
                        className="flex-1 rounded-md border border-emerald-400 bg-white px-2 py-1 text-[11px]"
                      />
                      <button
                        type="button"
                        onClick={() => {
                          const clean = items.filter((x) => x !== "—");
                          saveNotes(kind, [...clean, editingNote.draft].filter(Boolean));
                        }}
                        className="rounded-md bg-[#006837] p-1 text-white cursor-pointer"
                      >
                        <Check className="h-3 w-3" />
                      </button>
                    </div>
                  )}
                </div>
              </div>
            );
          })}
        </div>
      </Card>
    </motion.div>
  );
}
