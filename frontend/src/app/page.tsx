"use client";

import React, { useEffect, useState } from "react";
import { AnimatePresence } from "framer-motion";
import { fetchCatalog, fetchSession, fetchSubmissions } from "@/lib/api";
import type {
  DealerOption,
  NcpItemSpec,
  OwnProductSpec,
  SubmissionRecord,
  TabId,
  UserSession,
} from "@/lib/types";
import { GenerateReportView } from "@/components/GenerateReportView";
import { HistoryView } from "@/components/HistoryView";
import { MapDashboardView } from "@/components/MapDashboardView";
import { Navbar } from "@/components/Navbar";
import { NewSurveyView } from "@/components/NewSurveyView";
import { SummaryStatusView } from "@/components/SummaryStatusView";

const DEFAULT_SESSION: UserSession = {
  userId: 5400514256,
  username: "Phearom6996",
  isAdmin: true,
  role: "admin",
  allowedTabs: ["report", "map", "summary"],
};

export default function HomePage() {
  const [session, setSession] = useState<UserSession>(DEFAULT_SESSION);
  const [activeTab, setActiveTab] = useState<TabId>("report");
  const [selectedDealer, setSelectedDealer] = useState("ALL");
  const [dealers, setDealers] = useState<DealerOption[]>([]);
  const [ownProducts, setOwnProducts] = useState<OwnProductSpec[]>([]);
  const [ncpItems, setNcpItems] = useState<NcpItemSpec[]>([]);
  const [history, setHistory] = useState<SubmissionRecord[]>([]);

  const reloadHistory = async (uid?: number) => {
    try {
      const res = await fetchSubmissions(uid);
      setHistory(res.items);
    } catch {
      // ignore if backend not started yet
    }
  };

  useEffect(() => {
    const tg = (window as unknown as { Telegram?: { WebApp?: { ready?: () => void; expand?: () => void; initDataUnsafe?: { user?: { id?: number } } } } }).Telegram?.WebApp;
    try { tg?.ready?.(); tg?.expand?.(); } catch { /* ignore */ }
    const tgUid = tg?.initDataUnsafe?.user?.id;
    const params = new URLSearchParams(window.location.search);
    const adminParam = params.get("admin_id");
    const uid = tgUid ? Number(tgUid) : adminParam ? Number(adminParam) : 0;

    fetchSession(uid || undefined)
      .then((s) => {
        setSession(s);
        setActiveTab(s.isAdmin ? "report" : "new");
        reloadHistory(s.userId);
      })
      .catch(() => {
        reloadHistory(uid || undefined);
      });

    fetchCatalog()
      .then((cat) => {
        setDealers(cat.dealers);
        setOwnProducts(cat.ownProducts);
        setNcpItems(cat.ncpItems);
      })
      .catch(() => {});
  }, []);

  const handleOpenDealerReport = (rd: string) => {
    setSelectedDealer(rd);
    setActiveTab("report");
  };

  return (
    <div className="min-h-screen bg-[#f6f8fa]">
      <Navbar
        session={session}
        activeTab={activeTab}
        onSelectTab={setActiveTab}
        historyCount={history.length}
      />
      <main className="mx-auto max-w-7xl px-4 py-6 sm:px-6">
        <AnimatePresence mode="wait">
          {activeTab === "report" && session.isAdmin && (
            <GenerateReportView
              key="report"
              selectedDealer={selectedDealer}
              onSelectDealer={setSelectedDealer}
              dealers={dealers}
              ownProducts={ownProducts}
            />
          )}
          {activeTab === "map" && session.isAdmin && (
            <MapDashboardView
              key="map"
              selectedDealer={selectedDealer}
              onSelectDealer={setSelectedDealer}
              dealers={dealers}
            />
          )}
          {activeTab === "summary" && session.isAdmin && (
            <SummaryStatusView
              key="summary"
              onOpenDealerReport={handleOpenDealerReport}
            />
          )}
          {activeTab === "new" && !session.isAdmin && (
            <NewSurveyView
              key="new"
              ncpItems={ncpItems}
              userId={session.userId}
              onSubmitted={() => reloadHistory(session.userId)}
            />
          )}
          {activeTab === "history" && !session.isAdmin && (
            <HistoryView
              key="history"
              items={history}
              onChanged={() => reloadHistory(session.userId)}
            />
          )}
        </AnimatePresence>
      </main>
    </div>
  );
}
