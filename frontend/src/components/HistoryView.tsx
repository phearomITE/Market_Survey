"use client";

import React from "react";
import { motion } from "framer-motion";
import { Calendar, Trash2 } from "lucide-react";
import { deleteSubmission } from "@/lib/api";
import type { SubmissionRecord } from "@/lib/types";
import { Badge } from "./ui/badge";
import { Card } from "./ui/card";

interface HistoryViewProps {
  items: SubmissionRecord[];
  onChanged: () => void;
}

export function HistoryView({ items, onChanged }: HistoryViewProps) {
  const handleDelete = async (id: string) => {
    await deleteSubmission(id);
    onChanged();
  };

  return (
    <motion.div
      initial={{ opacity: 0, y: 10 }}
      animate={{ opacity: 1, y: 0 }}
      transition={{ duration: 0.24 }}
      className="mx-auto max-w-3xl space-y-4"
    >
      <Card className="flex flex-wrap items-center justify-between gap-3 p-4 sm:p-5">
        <div>
          <div className="flex items-center gap-2">
            <h2 className="text-sm font-bold text-slate-900 sm:text-base">Submission History</h2>
            <Badge tone="emerald">
              <Calendar className="h-3 w-3" />
              Current Week
            </Badge>
          </div>
          <p className="mt-0.5 text-xs text-slate-500">
            Synced live with FastAPI &amp; MongoDB Atlas
          </p>
        </div>
      </Card>

      {items.length === 0 ? (
        <Card className="p-8 text-center text-xs text-slate-400">
          No submissions recorded yet. Submit a survey from the New Survey tab.
        </Card>
      ) : (
        <div className="space-y-2.5">
          {items.map((item) => (
            <Card
              key={item.id}
              className="flex items-start justify-between gap-3 p-4 hover:border-emerald-200 transition-colors"
            >
              <div className="space-y-1">
                <div className="flex flex-wrap items-center gap-2">
                  <span className="text-xs font-bold text-slate-900">{item.outlet_name}</span>
                  <Badge tone="emerald">{item.region_dealer}</Badge>
                  <Badge tone="slate">{item.outlet_type}</Badge>
                </div>
                <div className="text-[11px] text-slate-500">{item.report_date}</div>
                {item.key_issues_detail && (
                  <p className="text-[11px] text-slate-700">{item.key_issues_detail}</p>
                )}
              </div>
              <button
                type="button"
                onClick={() => handleDelete(item.id)}
                title="Delete submission"
                className="rounded-lg p-1.5 text-slate-400 hover:bg-rose-50 hover:text-rose-600 cursor-pointer"
              >
                <Trash2 className="h-4 w-4" />
              </button>
            </Card>
          ))}
        </div>
      )}
    </motion.div>
  );
}
