"use client";

import React, { useState } from "react";
import { motion } from "framer-motion";
import { CheckCircle2, FileEdit, Lightbulb, Send } from "lucide-react";
import { createSubmission } from "@/lib/api";
import type { NcpItemSpec } from "@/lib/types";
import { Button } from "./ui/button";
import { Card } from "./ui/card";
import { Input } from "./ui/input";

interface NewSurveyViewProps {
  ncpItems: NcpItemSpec[];
  userId?: number;
  onSubmitted: () => void;
}

const REGIONS = ["R1", "R2", "R3", "R4", "R5", "R6", "R7", "R8"];
const OUTLET_TYPES = ["Wholesale", "Drink Shop", "Wet Market", "Trolley"] as const;
const SALE_STATUSES = [
  { val: "no_sale", label: "អត់មានលក់" },
  { val: "sale", label: "មានលក់" },
  { val: "fast_sale", label: "លក់ដាច់" },
] as const;

export function NewSurveyView({ ncpItems, userId, onSubmitted }: NewSurveyViewProps) {
  const [region, setRegion] = useState("R1");
  const [dealer, setDealer] = useState("");
  const [outletName, setOutletName] = useState("");
  const [outletType, setOutletType] = useState<(typeof OUTLET_TYPES)[number]>("Drink Shop");
  const [ncpState, setNcpState] = useState<
    Record<string, { status: "no_sale" | "sale" | "fast_sale"; volume?: number }>
  >({});
  const [issues, setIssues] = useState("");
  const [suggestions, setSuggestions] = useState("");
  const [submitting, setSubmitting] = useState(false);
  const [error, setError] = useState("");
  const [success, setSuccess] = useState("");

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    setError("");
    setSuccess("");

    if (!dealer.trim() || !outletName.trim()) {
      setError("Please fill Dealer and Outlet Name.");
      return;
    }
    for (const item of ncpItems) {
      const entry = ncpState[item.key];
      if (!entry?.status) {
        setError(`Please select sale status for ${item.label}.`);
        return;
      }
      if ((entry.status === "sale" || entry.status === "fast_sale") && (entry.volume === undefined || Number.isNaN(entry.volume))) {
        setError(`Please enter Volume (ctn) for ${item.label}.`);
        return;
      }
    }

    setSubmitting(true);
    try {
      await createSubmission(
        {
          region,
          dealer: dealer.trim().toUpperCase(),
          report_type: "GT",
          outlet_type: outletType,
          outlet_name: outletName.trim(),
          ncp_stock: ncpState,
          key_issues_detail: issues.trim(),
          initiative_idea_suggestion: suggestions.trim(),
        },
        userId
      );
      setSuccess("Survey submitted successfully to MongoDB!");
      setOutletName("");
      setIssues("");
      setSuggestions("");
      setNcpState({});
      onSubmitted();
    } catch {
      setError("Could not submit survey. Please check API connection.");
    } finally {
      setSubmitting(false);
    }
  };

  return (
    <motion.form
      initial={{ opacity: 0, y: 10 }}
      animate={{ opacity: 1, y: 0 }}
      transition={{ duration: 0.24 }}
      onSubmit={handleSubmit}
      className="mx-auto max-w-3xl space-y-4"
    >
      {error && (
        <div className="rounded-xl border border-rose-200 bg-rose-50 px-4 py-3 text-xs font-semibold text-rose-700">
          {error}
        </div>
      )}
      {success && (
        <div className="flex items-center gap-2 rounded-xl border border-emerald-200 bg-emerald-50 px-4 py-3 text-xs font-semibold text-[#006837]">
          <CheckCircle2 className="h-4 w-4" />
          {success}
        </div>
      )}

      {/* Section 1: Outlet Info */}
      <Card className="p-4 sm:p-5 space-y-4">
        <div className="border-b border-slate-100 pb-3">
          <h2 className="text-sm font-bold text-slate-900">1. OUTLET INFORMATION</h2>
          <p className="text-[11px] text-slate-500">General Trade (GT) Field Survey</p>
        </div>

        <div className="grid grid-cols-1 gap-3.5 sm:grid-cols-2">
          <div>
            <label className="mb-1 block text-xs font-semibold text-slate-700">Region *</label>
            <select
              value={region}
              onChange={(e) => setRegion(e.target.value)}
              className="h-9 w-full rounded-xl border border-slate-200 bg-slate-50 px-3 text-xs font-semibold text-slate-800"
            >
              {REGIONS.map((r) => (
                <option key={r} value={r}>
                  {r}
                </option>
              ))}
            </select>
          </div>
          <div>
            <label className="mb-1 block text-xs font-semibold text-slate-700">Dealer Code *</label>
            <Input
              value={dealer}
              onChange={(e) => setDealer(e.target.value)}
              placeholder="e.g. CA1, PKB4, RTK4"
            />
          </div>
          <div>
            <label className="mb-1 block text-xs font-semibold text-slate-700">Outlet Name *</label>
            <Input
              value={outletName}
              onChange={(e) => setOutletName(e.target.value)}
              placeholder="Enter outlet name..."
            />
          </div>
          <div>
            <label className="mb-1 block text-xs font-semibold text-slate-700">Outlet Type *</label>
            <select
              value={outletType}
              onChange={(e) => setOutletType(e.target.value as (typeof OUTLET_TYPES)[number])}
              className="h-9 w-full rounded-xl border border-slate-200 bg-slate-50 px-3 text-xs font-semibold text-slate-800"
            >
              {OUTLET_TYPES.map((t) => (
                <option key={t} value={t}>
                  {t}
                </option>
              ))}
            </select>
          </div>
        </div>
      </Card>

      {/* 5 Required NCP Outlet Stock Cards (Above Section 2) */}
      <Card className="p-4 sm:p-5 space-y-3">
        <div className="border-b border-slate-100 pb-3">
          <h2 className="text-sm font-bold text-rose-700">
            PRODUCT CHECK BY TYPE / ផលិតផលតាមប្រភេទ
          </h2>
          <p className="mt-1 text-[11px] text-slate-500">
            Select sale status first; Volume (ctn) appears only for មានលក់ / លក់ដាច់.
          </p>
          <p className="mt-1 text-xs font-bold text-[#006837]">
            សូមបំពេញចំនួនស្តុកផលិតផលខាងក្រោមនេះដែលមានតាមម៉ូយ
          </p>
        </div>

        <div className="space-y-2.5">
          {ncpItems.map((item) => {
            const cur = ncpState[item.key];
            const showVol = cur?.status === "sale" || cur?.status === "fast_sale";
            return (
              <div
                key={item.key}
                className="rounded-xl border border-slate-200/90 bg-slate-50/60 p-3.5"
              >
                <div className="text-xs font-bold text-[#006837]">{item.label}</div>
                <div className="mt-0.5 mb-2 text-[11px] font-semibold text-slate-700">
                  <span className="text-rose-500">*</span> {item.label} - ស្ថានភាពលក់
                </div>
                <div className="grid grid-cols-3 gap-2">
                  {SALE_STATUSES.map((opt) => {
                    const active = cur?.status === opt.val;
                    return (
                      <button
                        key={opt.val}
                        type="button"
                        onClick={() =>
                          setNcpState((prev) => ({
                            ...prev,
                            [item.key]: {
                              status: opt.val,
                              volume: opt.val === "no_sale" ? undefined : prev[item.key]?.volume,
                            },
                          }))
                        }
                        className={`rounded-xl border py-2 text-[11px] font-bold transition-all cursor-pointer ${
                          active
                            ? "border-[#006837] bg-[#006837] text-white shadow-sm"
                            : "border-slate-200 bg-white text-slate-700 hover:border-emerald-300"
                        }`}
                      >
                        {opt.label}
                      </button>
                    );
                  })}
                </div>
                {showVol && (
                  <div className="mt-3 border-t border-slate-200 pt-2.5">
                    <label className="mb-1 block text-[11px] font-bold text-slate-700">
                      <span className="text-rose-500">*</span> {item.label} - Volume (ctn)
                    </label>
                    <Input
                      type="number"
                      min={0}
                      value={cur?.volume ?? ""}
                      onChange={(e) =>
                        setNcpState((prev) => ({
                          ...prev,
                          [item.key]: {
                            ...prev[item.key],
                            volume: e.target.value === "" ? undefined : Number(e.target.value),
                          },
                        }))
                      }
                      placeholder="Enter volume (ctn)..."
                    />
                  </div>
                )}
              </div>
            );
          })}
        </div>
      </Card>

      {/* Section 3: Guided 1-Sentence Khmer Issues & Suggestions */}
      <Card className="p-4 sm:p-5 space-y-4">
        <div className="border-b border-slate-100 pb-3">
          <h2 className="text-sm font-bold text-slate-900">
            3. KEY ISSUES &amp; SUGGESTIONS (បញ្ហាទីផ្សារ &amp; បញ្ហាត្រូវដោះស្រាយ)
          </h2>
        </div>

        <div className="space-y-2">
          <div className="rounded-xl border border-emerald-200/80 bg-emerald-50/60 p-3 text-[11px]">
            <div className="flex items-center gap-1.5 font-bold text-[#006837]">
              <FileEdit className="h-3.5 w-3.5" />
              ទម្រង់សរសេរ បញ្ហាទីផ្សារ (១ ប្រយោគមានន័យពេញលេញ)
            </div>
            <div className="mt-0.5 text-[10.5px] text-slate-500">
              [ទីតាំង/ឈ្មោះម៉ូយ] + [ឈ្មោះផលិតផល] + [បញ្ហាជាក់ស្តែង]
            </div>
            <button
              type="button"
              onClick={() =>
                setIssues((prev) =>
                  prev
                    ? `${prev}\nនៅ [ឈ្មោះផ្សារ/ភូមិ] ម៉ូយ [ឈ្មោះម៉ូយ] ខ្វះស្តុក/លក់យឺត [ឈ្មោះផលិតផល] (ពិន្ទុ ...:10)។`
                    : "នៅ [ឈ្មោះផ្សារ/ភូមិ] ម៉ូយ [ឈ្មោះម៉ូយ] ខ្វះស្តុក/លក់យឺត [ឈ្មោះផលិតផល] (ពិន្ទុ ...:10)។"
                )
              }
              className="mt-1.5 rounded-lg border border-emerald-300 bg-white px-2.5 py-1 text-[10.5px] font-semibold text-[#006837] hover:bg-emerald-50 cursor-pointer"
            >
              + ប្រើគំរូប្រយោគស្អាត
            </button>
          </div>
          <textarea
            rows={3}
            value={issues}
            onChange={(e) => setIssues(e.target.value)}
            placeholder="Write Key Issues (បញ្ហាទីផ្សារ)..."
            className="w-full rounded-xl border border-slate-200 bg-slate-50/70 p-3 text-xs focus:border-[#006837] focus:bg-white focus:outline-none"
          />
        </div>

        <div className="space-y-2">
          <div className="rounded-xl border border-emerald-200/80 bg-emerald-50/60 p-3 text-[11px]">
            <div className="flex items-center gap-1.5 font-bold text-[#006837]">
              <Lightbulb className="h-3.5 w-3.5" />
              ទម្រង់សរសេរ បញ្ហាត្រូវដោះស្រាយ (១ ប្រយោគមានន័យពេញលេញ)
            </div>
            <div className="mt-0.5 text-[10.5px] text-slate-500">
              [អ្នកទទួលខុសត្រូវ] + [សកម្មភាពត្រូវធ្វើ] + [ពេលវេលា/គោលដៅ]
            </div>
            <button
              type="button"
              onClick={() =>
                setSuggestions((prev) =>
                  prev
                    ? `${prev}\nស្នើសុំ [សែលប្រចាំតំបន់/ក្រុមការងារ] ចុះជំរុញ [ផលិតផល/ប្រូម៉ូសិន] ជូនម៉ូយ [ឈ្មោះម៉ូយ] ត្រឹម [ថ្ងៃទី/សប្តាហ៍ក្រោយ]។`
                    : "ស្នើសុំ [សែលប្រចាំតំបន់/ក្រុមការងារ] ចុះជំរុញ [ផលិតផល/ប្រូម៉ូសិន] ជូនម៉ូយ [ឈ្មោះម៉ូយ] ត្រឹម [ថ្ងៃទី/សប្តាហ៍ក្រោយ]។"
                )
              }
              className="mt-1.5 rounded-lg border border-emerald-300 bg-white px-2.5 py-1 text-[10.5px] font-semibold text-[#006837] hover:bg-emerald-50 cursor-pointer"
            >
              + ប្រើគំរូប្រយោគស្អាត
            </button>
          </div>
          <textarea
            rows={3}
            value={suggestions}
            onChange={(e) => setSuggestions(e.target.value)}
            placeholder="Write Suggestions (បញ្ហាត្រូវដោះស្រាយ)..."
            className="w-full rounded-xl border border-slate-200 bg-slate-50/70 p-3 text-xs focus:border-[#006837] focus:bg-white focus:outline-none"
          />
        </div>

        {/* Single Green Submit Survey Button */}
        <Button type="submit" disabled={submitting} className="h-11 w-full text-sm">
          <Send className="h-4 w-4" />
          {submitting ? "Submitting..." : "Submit Survey"}
        </Button>
      </Card>
    </motion.form>
  );
}
