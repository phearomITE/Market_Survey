r"""Upgrade Map Dashboard & Telegram Mini App in survey_preview.html & modern_dashboard.html:
1. Role-Based Access in TMA:
   - Normal Users: 2 tabs only (New Survey, Submission History)
   - Admin (Telegram ID 5400514256): all 4 tabs (+ Generate Report, Map Dashboard LIVE)
   - Preview toggle pill when running outside Telegram to test Admin vs User view.
2. Remove Sheet 2: Own Win-Lose Map from Generate Report.
3. Strict GT Survey Form Products & Competitors ONLY (18 Own SKUs, zero ORD/NCP, zero external brands).
4. Real Cambodia District & Commune boundary lines from Map_KML.kml inside selected Dealer (e.g. CA1).
5. Remove floating on-map callout box (blue-circled in user screenshot) and replace with
   Commune & Village Movement Risk Note (Emergency <5 | Critical 5-7 | Normal 8-10) showing
   Commune, Village, and selected Product(s) with Base-10 movement rate.
6. History Movement Rate — Last Week vs Current Week with exact 6 columns:
   Own Product | Last Movement | Current Movement (small Red : Big #008445) | Competitor |
   Last Week Outlet Visit | Current Week Outlet Visit.
7. Remove 3 Automated Insight cards, CMFB vs. Competitor Offtake Benchmark, and Recent Field Submissions.
8. Executive PNG Export: Selected Product Matchup Cards + Clean Map (with District/Commune lines & CMFB logo)
   + Commune/Village Risk Notes + History Movement Rate table.
"""
from __future__ import annotations

import base64
import csv
import io
import json
import re
from pathlib import Path

from PIL import Image

ROOT = Path(__file__).resolve().parents[1]
ARTIFACT_DIR = Path(r"C:\Users\User\.gemini\antigravity\brain\2f593a6e-5e22-4c0d-b703-cb2887e564ca")
KML_JSON = ROOT / "app" / "web" / "kml_territories.json"
KML_COMMUNES_JSON = ROOT / "app" / "web" / "kml_communes.json"
DEALER_STATIONS_CSV = Path(r"d:\Bot\telegram_sa_location_alert_bot\app\data\dealer_stations.csv")
DEALER_LOGO_PNG = ROOT / "app" / "web" / "cmfb_dealer_logo.png"

SURVEY_ARTIFACT = ARTIFACT_DIR / "survey_preview.html"
DASHBOARD_ARTIFACT = ARTIFACT_DIR / "cmfb_white_dashboard.html"
WEB_SURVEY = ROOT / "app" / "web" / "survey_preview.html"
WEB_TMA = ROOT / "app" / "web" / "tma_preview.html"
WEB_DASHBOARD = ROOT / "app" / "web" / "modern_dashboard.html"


def load_dealer_stations() -> list[dict]:
    if not DEALER_STATIONS_CSV.exists():
        return []
    by_code: dict[str, dict] = {}
    with DEALER_STATIONS_CSV.open("r", encoding="utf-8-sig", newline="") as f:
        for row in csv.DictReader(f):
            code = (row.get("Dealer") or "").strip().upper()
            region = (row.get("Region") or "").strip().upper()
            if not code:
                continue
            try:
                lat = float(row["Latitude"])
                lon = float(row["Longitude"])
            except (KeyError, ValueError, TypeError):
                continue
            by_code[code] = {"dealer": code, "region": region, "lat": round(lat, 6), "lon": round(lon, 6)}
    return sorted(by_code.values(), key=lambda x: (x["region"], x["dealer"]))


def load_dealer_logo_data_uri() -> str:
    if not DEALER_LOGO_PNG.exists():
        return ""
    im = Image.open(DEALER_LOGO_PNG).convert("RGBA")
    bbox = im.getbbox()
    if bbox:
        im = im.crop(bbox)
    w, h = im.size
    side = max(w, h)
    sq = Image.new("RGBA", (side, side), (255, 255, 255, 0))
    sq.paste(im, ((side - w) // 2, (side - h) // 2), im)
    sq = sq.resize((72, 72), Image.LANCZOS)
    buf = io.BytesIO()
    sq.save(buf, format="PNG", optimize=True)
    return "data:image/png;base64," + base64.b64encode(buf.getvalue()).decode("ascii")


NEW_VIEW_MAP_HTML = """    <!-- ==================== VIEW 4: INTERACTIVE WIN / LOSE MAP DASHBOARD ==================== -->
    <section id="view-map" class="hidden space-y-5 spring-in">
      <style>
        .cmfb-dash-card {
          background: #ffffff;
          border: 1px solid rgba(226, 232, 240, 0.85);
          border-radius: 20px;
          box-shadow: 0 1px 2px rgba(15, 23, 42, 0.03), 0 8px 24px -16px rgba(15, 23, 42, 0.08);
          transition: transform 0.28s cubic-bezier(0.22, 1, 0.36, 1), box-shadow 0.28s cubic-bezier(0.22, 1, 0.36, 1), border-color 0.2s ease;
        }
        .cmfb-dash-card:hover {
          box-shadow: 0 4px 12px rgba(15, 23, 42, 0.04), 0 14px 32px -16px rgba(15, 23, 42, 0.12);
        }
        .cmfb-kpi-lift:hover { transform: translateY(-2px); }
        .cmfb-scroll-strip {
          scrollbar-width: thin;
          scrollbar-color: rgba(148, 163, 184, 0.4) transparent;
        }
        .cmfb-scroll-strip::-webkit-scrollbar { height: 5px; width: 5px; }
        .cmfb-scroll-strip::-webkit-scrollbar-thumb { background: rgba(148, 163, 184, 0.38); border-radius: 999px; }
        .cmfb-scroll-strip::-webkit-scrollbar-track { background: transparent; }
        .ms-popover { animation: cmfbPopIn 0.18s cubic-bezier(0.22, 1, 0.36, 1) both; }
        @keyframes cmfbPopIn {
          0% { opacity: 0; transform: translateY(6px) scale(0.985); }
          100% { opacity: 1; transform: translateY(0) scale(1); }
        }
      </style>

      <!-- Clean & Premium White Executive Dashboard Shell -->
      <div class="bg-[#f8fafc] text-slate-900 rounded-[28px] p-4 sm:p-6 border border-slate-200/80 shadow-[0_24px_60px_-28px_rgba(15,23,42,0.16)] space-y-5">

        <!-- 1. Executive Header Bar -->
        <div class="flex flex-wrap items-center justify-between gap-4 pb-4 border-b border-slate-200/75">
          <div class="flex items-center gap-3.5">
            <div class="w-11 h-11 rounded-2xl bg-gradient-to-br from-emerald-600 to-[#005a2b] text-white flex items-center justify-center shrink-0 shadow-[0_8px_20px_-6px_rgba(0,104,55,0.45)]">
              <svg class="w-5 h-5" fill="none" stroke="currentColor" stroke-width="2.1" viewBox="0 0 24 24">
                <path stroke-linecap="round" stroke-linejoin="round" d="M9 20l-5.447-2.724A1 1 0 013 16.382V5.618a1 1 0 011.447-.894L9 7m0 13l6-3m-6 3V7m6 10l4.553 2.276A1 1 0 0021 18.382V7.618a1 1 0 00-.553-.894L15 4m0 13V4m0 0L9 7"/>
              </svg>
            </div>
            <div>
              <div class="flex flex-wrap items-center gap-2">
                <h2 class="text-base sm:text-lg font-extrabold text-slate-900 tracking-tight">CMFB Executive Market &amp; Movement Map</h2>
                <span id="dash-map-region-badge" class="px-2.5 py-0.5 rounded-full text-[11px] font-bold bg-emerald-50 text-emerald-700 border border-emerald-200/80 tabular-nums">
                  65 Dealers • 500 Outlets • 18 SKUs
                </span>
              </div>
              <p id="dash-active-context" class="text-xs text-slate-500 mt-0.5">
                Cambodia Live Satellite &amp; KML Movement Intelligence • Survey Form Products Only • Base-10 Movement
              </p>
            </div>
          </div>

          <div class="flex flex-wrap items-center gap-2">
            <select id="dash-source-sel" onchange="onDashSourceChange(this.value)"
              class="rounded-xl bg-white hover:bg-slate-50 border border-slate-200 px-3 py-2 text-xs font-semibold text-slate-700 focus:outline-none focus:border-emerald-600 transition-colors cursor-pointer shadow-2xs">
              <option value="template">Nationwide (500 Outlets)</option>
              <option value="live">Live Week Data</option>
            </select>
            <button type="button" onclick="downloadDashboardMapPNG()"
              class="tap-spring px-3.5 py-2 rounded-xl text-xs font-semibold bg-white text-slate-700 border border-slate-200 hover:border-emerald-300 hover:text-emerald-700 shadow-2xs cursor-pointer flex items-center gap-1.5">
              <span>🖼️</span>
              <span>Export PNG</span>
            </button>
            <button type="button" onclick="downloadReportExcel()"
              class="tap-spring px-3.5 py-2 rounded-xl text-xs font-bold text-white shadow-sm hover:opacity-95 cursor-pointer flex items-center gap-1.5"
              style="background-color: #006837;">
              <span>📥</span>
              <span>Excel (.xlsx)</span>
            </button>
          </div>
        </div>

        <!-- 2. Multi-Select 5-Filter Command Bar -->
        <div id="dash-filter-bar" class="cmfb-dash-card p-3.5 flex flex-wrap items-end gap-2.5 relative z-30">
          <div class="flex-1 min-w-[112px] relative" data-ms-root="region">
            <label class="block text-[10px] font-bold uppercase tracking-wider text-slate-400 mb-1">Region</label>
            <button type="button" id="ms-btn-region" onclick="toggleMsDropdown('region', event)"
              class="w-full flex items-center justify-between gap-2 rounded-xl bg-slate-50/90 hover:bg-white border border-slate-200/90 px-2.5 py-2 text-xs font-semibold text-slate-800 transition-all cursor-pointer">
              <span id="ms-lbl-region" class="truncate">All</span>
              <svg class="w-3.5 h-3.5 text-slate-400 shrink-0" fill="none" stroke="currentColor" stroke-width="2.2" viewBox="0 0 24 24"><path stroke-linecap="round" stroke-linejoin="round" d="M19 9l-7 7-7-7"/></svg>
            </button>
            <div id="ms-pop-region" class="hidden ms-popover absolute left-0 top-full mt-1.5 w-48 bg-white rounded-2xl border border-slate-200 shadow-2xl p-2 z-50">
              <div class="flex items-center justify-between px-1.5 pb-1.5 mb-1 border-b border-slate-100 text-[10px] font-bold">
                <button type="button" onclick="msSelectAll('region')" class="text-emerald-700 hover:underline cursor-pointer">All</button>
                <button type="button" onclick="msClear('region')" class="text-slate-400 hover:text-rose-600 cursor-pointer">Clear</button>
              </div>
              <div id="ms-list-region" class="max-h-52 overflow-y-auto space-y-0.5 cmfb-scroll-strip"></div>
            </div>
          </div>

          <div class="flex-1 min-w-[126px] relative" data-ms-root="dealer">
            <label class="block text-[10px] font-bold uppercase tracking-wider text-slate-400 mb-1">Dealer</label>
            <button type="button" id="ms-btn-dealer" onclick="toggleMsDropdown('dealer', event)"
              class="w-full flex items-center justify-between gap-2 rounded-xl bg-slate-50/90 hover:bg-white border border-slate-200/90 px-2.5 py-2 text-xs font-semibold text-slate-800 transition-all cursor-pointer">
              <span id="ms-lbl-dealer" class="truncate">All (65)</span>
              <svg class="w-3.5 h-3.5 text-slate-400 shrink-0" fill="none" stroke="currentColor" stroke-width="2.2" viewBox="0 0 24 24"><path stroke-linecap="round" stroke-linejoin="round" d="M19 9l-7 7-7-7"/></svg>
            </button>
            <div id="ms-pop-dealer" class="hidden ms-popover absolute left-0 top-full mt-1.5 w-56 bg-white rounded-2xl border border-slate-200 shadow-2xl p-2 z-50">
              <input type="text" id="ms-search-dealer" oninput="renderMsList('dealer')" placeholder="Search dealer..."
                class="w-full rounded-lg bg-slate-50 border border-slate-200 px-2 py-1 text-[11px] mb-1.5 focus:outline-none focus:border-emerald-500" />
              <div class="flex items-center justify-between px-1.5 pb-1.5 mb-1 border-b border-slate-100 text-[10px] font-bold">
                <button type="button" onclick="msSelectAll('dealer')" class="text-emerald-700 hover:underline cursor-pointer">Select All</button>
                <button type="button" onclick="msClear('dealer')" class="text-slate-400 hover:text-rose-600 cursor-pointer">Clear</button>
              </div>
              <div id="ms-list-dealer" class="max-h-56 overflow-y-auto space-y-0.5 cmfb-scroll-strip"></div>
            </div>
          </div>

          <div class="flex-1 min-w-[140px] relative" data-ms-root="province">
            <label class="block text-[10px] font-bold uppercase tracking-wider text-slate-400 mb-1">Province</label>
            <button type="button" id="ms-btn-province" onclick="toggleMsDropdown('province', event)"
              class="w-full flex items-center justify-between gap-2 rounded-xl bg-slate-50/90 hover:bg-white border border-slate-200/90 px-2.5 py-2 text-xs font-semibold text-slate-800 transition-all cursor-pointer">
              <span id="ms-lbl-province" class="truncate">All (25)</span>
              <svg class="w-3.5 h-3.5 text-slate-400 shrink-0" fill="none" stroke="currentColor" stroke-width="2.2" viewBox="0 0 24 24"><path stroke-linecap="round" stroke-linejoin="round" d="M19 9l-7 7-7-7"/></svg>
            </button>
            <div id="ms-pop-province" class="hidden ms-popover absolute left-0 top-full mt-1.5 w-60 bg-white rounded-2xl border border-slate-200 shadow-2xl p-2 z-50">
              <input type="text" id="ms-search-province" oninput="renderMsList('province')" placeholder="Search province..."
                class="w-full rounded-lg bg-slate-50 border border-slate-200 px-2 py-1 text-[11px] mb-1.5 focus:outline-none focus:border-emerald-500" />
              <div class="flex items-center justify-between px-1.5 pb-1.5 mb-1 border-b border-slate-100 text-[10px] font-bold">
                <button type="button" onclick="msSelectAll('province')" class="text-emerald-700 hover:underline cursor-pointer">Select All</button>
                <button type="button" onclick="msClear('province')" class="text-slate-400 hover:text-rose-600 cursor-pointer">Clear</button>
              </div>
              <div id="ms-list-province" class="max-h-56 overflow-y-auto space-y-0.5 cmfb-scroll-strip"></div>
            </div>
          </div>

          <div class="flex-1 min-w-[120px] relative" data-ms-root="category">
            <label class="block text-[10px] font-bold uppercase tracking-wider text-slate-400 mb-1">Category</label>
            <button type="button" id="ms-btn-category" onclick="toggleMsDropdown('category', event)"
              class="w-full flex items-center justify-between gap-2 rounded-xl bg-slate-50/90 hover:bg-white border border-slate-200/90 px-2.5 py-2 text-xs font-semibold text-slate-800 transition-all cursor-pointer">
              <span id="ms-lbl-category" class="truncate">All</span>
              <svg class="w-3.5 h-3.5 text-slate-400 shrink-0" fill="none" stroke="currentColor" stroke-width="2.2" viewBox="0 0 24 24"><path stroke-linecap="round" stroke-linejoin="round" d="M19 9l-7 7-7-7"/></svg>
            </button>
            <div id="ms-pop-category" class="hidden ms-popover absolute left-0 top-full mt-1.5 w-48 bg-white rounded-2xl border border-slate-200 shadow-2xl p-2 z-50">
              <div class="flex items-center justify-between px-1.5 pb-1.5 mb-1 border-b border-slate-100 text-[10px] font-bold">
                <button type="button" onclick="msSelectAll('category')" class="text-emerald-700 hover:underline cursor-pointer">All</button>
                <button type="button" onclick="msClear('category')" class="text-slate-400 hover:text-rose-600 cursor-pointer">Clear</button>
              </div>
              <div id="ms-list-category" class="max-h-48 overflow-y-auto space-y-0.5 cmfb-scroll-strip"></div>
            </div>
          </div>

          <div class="flex-[1.35] min-w-[168px] relative" data-ms-root="product">
            <label class="block text-[10px] font-bold uppercase tracking-wider text-slate-400 mb-1">Product</label>
            <button type="button" id="ms-btn-product" onclick="toggleMsDropdown('product', event)"
              class="w-full flex items-center justify-between gap-2 rounded-xl bg-slate-50/90 hover:bg-white border border-slate-200/90 px-2.5 py-2 text-xs font-semibold text-slate-800 transition-all cursor-pointer">
              <span id="ms-lbl-product" class="truncate">All (18)</span>
              <svg class="w-3.5 h-3.5 text-slate-400 shrink-0" fill="none" stroke="currentColor" stroke-width="2.2" viewBox="0 0 24 24"><path stroke-linecap="round" stroke-linejoin="round" d="M19 9l-7 7-7-7"/></svg>
            </button>
            <div id="ms-pop-product" class="hidden ms-popover absolute right-0 sm:left-0 top-full mt-1.5 w-64 bg-white rounded-2xl border border-slate-200 shadow-2xl p-2 z-50">
              <input type="text" id="ms-search-product" oninput="renderMsList('product')" placeholder="Search product..."
                class="w-full rounded-lg bg-slate-50 border border-slate-200 px-2 py-1 text-[11px] mb-1.5 focus:outline-none focus:border-emerald-500" />
              <div class="flex items-center justify-between px-1.5 pb-1.5 mb-1 border-b border-slate-100 text-[10px] font-bold">
                <button type="button" onclick="msSelectAll('product')" class="text-emerald-700 hover:underline cursor-pointer">Select All</button>
                <button type="button" onclick="msClear('product')" class="text-slate-400 hover:text-rose-600 cursor-pointer">Clear</button>
              </div>
              <div id="ms-list-product" class="max-h-60 overflow-y-auto space-y-0.5 cmfb-scroll-strip"></div>
            </div>
          </div>

          <button type="button" onclick="resetDashAllFilters()"
            class="tap-spring h-[34px] px-3.5 rounded-xl bg-slate-100 hover:bg-emerald-50 text-slate-600 hover:text-emerald-700 border border-slate-200/90 hover:border-emerald-200 text-xs font-bold transition-colors cursor-pointer shrink-0 flex items-center gap-1">
            <span>↺</span>
            <span>Reset</span>
          </button>
        </div>

        <!-- 3. Executive KPI Cards Row -->
        <div class="grid grid-cols-2 md:grid-cols-3 lg:grid-cols-5 gap-3">
          <div class="cmfb-dash-card cmfb-kpi-lift p-4 flex flex-col justify-between">
            <div class="flex items-center justify-between gap-2">
              <span class="text-[10px] font-bold uppercase tracking-wider text-slate-400">Outlets Visited</span>
              <span id="dash-kpi-total-wow" class="px-2 py-0.5 rounded-full text-[10px] font-bold bg-emerald-50 text-emerald-700 tabular-nums">+76 vs LW</span>
            </div>
            <div class="mt-2 flex items-baseline gap-2">
              <span id="dash-kpi-total" class="text-2xl sm:text-[28px] font-extrabold text-slate-900 tabular-nums leading-none">500</span>
              <span id="dash-kpi-lw-total" class="text-[11px] font-semibold text-slate-400 tabular-nums">LW: 424</span>
            </div>
            <div class="mt-3 h-1.5 w-full rounded-full bg-slate-100 overflow-hidden">
              <div id="dash-kpi-total-bar" class="h-full rounded-full bg-slate-800 transition-all duration-500" style="width: 100%"></div>
            </div>
            <div class="text-[10px] text-slate-400 mt-1.5 flex items-center justify-between">
              <span>GPS Verified</span>
              <span id="dash-kpi-cov-pct" class="font-bold text-slate-600 tabular-nums">+18% WoW</span>
            </div>
          </div>

          <div class="cmfb-dash-card cmfb-kpi-lift p-4 flex flex-col justify-between">
            <div class="flex items-center justify-between gap-2">
              <span class="text-[10px] font-bold uppercase tracking-wider text-emerald-700">Win Outlets</span>
              <span id="dash-kpi-win-pct" class="px-2 py-0.5 rounded-full text-[10px] font-bold bg-emerald-50 text-emerald-700 tabular-nums">0%</span>
            </div>
            <div class="mt-2 flex items-baseline gap-2">
              <span id="dash-kpi-win" class="text-2xl sm:text-[28px] font-extrabold text-emerald-600 tabular-nums leading-none">0</span>
              <span class="text-[11px] font-semibold text-emerald-600/80">CMFB leads</span>
            </div>
            <div class="mt-3 h-1.5 w-full rounded-full bg-emerald-100/70 overflow-hidden">
              <div id="dash-kpi-win-bar" class="h-full rounded-full bg-emerald-500 transition-all duration-500" style="width: 0%"></div>
            </div>
            <div class="text-[10px] text-slate-400 mt-1.5">CMFB outpaces rival</div>
          </div>

          <div class="cmfb-dash-card cmfb-kpi-lift p-4 flex flex-col justify-between">
            <div class="flex items-center justify-between gap-2">
              <span class="text-[10px] font-bold uppercase tracking-wider text-rose-700">Lose Outlets</span>
              <span id="dash-kpi-lose-pct" class="px-2 py-0.5 rounded-full text-[10px] font-bold bg-rose-50 text-rose-600 tabular-nums">0%</span>
            </div>
            <div class="mt-2 flex items-baseline gap-2">
              <span id="dash-kpi-lose" class="text-2xl sm:text-[28px] font-extrabold text-rose-600 tabular-nums leading-none">0</span>
              <span class="text-[11px] font-semibold text-rose-500/80">Rival leads</span>
            </div>
            <div class="mt-3 h-1.5 w-full rounded-full bg-rose-100/70 overflow-hidden">
              <div id="dash-kpi-lose-bar" class="h-full rounded-full bg-rose-500 transition-all duration-500" style="width: 0%"></div>
            </div>
            <div class="text-[10px] text-slate-400 mt-1.5">Competitor advantage</div>
          </div>

          <div class="cmfb-dash-card cmfb-kpi-lift p-4 flex flex-col justify-between">
            <div class="flex items-center justify-between gap-2">
              <span class="text-[10px] font-bold uppercase tracking-wider text-amber-700">Tie Outlets</span>
              <span id="dash-kpi-tie-pct" class="px-2 py-0.5 rounded-full text-[10px] font-bold bg-amber-50 text-amber-700 tabular-nums">0%</span>
            </div>
            <div class="mt-2 flex items-baseline gap-2">
              <span id="dash-kpi-tie" class="text-2xl sm:text-[28px] font-extrabold text-amber-500 tabular-nums leading-none">0</span>
              <span class="text-[11px] font-semibold text-slate-400">Balanced</span>
            </div>
            <div class="mt-3 h-1.5 w-full rounded-full bg-amber-100/70 overflow-hidden">
              <div id="dash-kpi-tie-bar" class="h-full rounded-full bg-amber-400 transition-all duration-500" style="width: 0%"></div>
            </div>
            <div class="text-[10px] text-slate-400 mt-1.5">Equal movement score</div>
          </div>

          <div class="col-span-2 md:col-span-1 rounded-[20px] p-4 bg-gradient-to-br from-[#006837] via-[#047857] to-[#065f46] text-white shadow-[0_14px_30px_-12px_rgba(0,104,55,0.48)] flex flex-col justify-between cmfb-kpi-lift transition-transform">
            <div class="flex items-center justify-between gap-2">
              <span class="text-[10px] font-bold uppercase tracking-wider text-emerald-100/90">CMFB Win Rate</span>
              <span id="dash-kpi-move-pill" class="px-2 py-0.5 rounded-full text-[10px] font-bold bg-white/15 text-white tabular-nums">Avg 9/10</span>
            </div>
            <div class="mt-2 flex items-baseline justify-between gap-2">
              <span id="dash-kpi-rate" class="text-2xl sm:text-[28px] font-extrabold tabular-nums leading-none">0%</span>
              <span id="dash-kpi-move-wow" class="text-[11px] font-bold text-emerald-200 tabular-nums">▲ +1 WoW</span>
            </div>
            <div class="mt-3 h-1.5 w-full rounded-full bg-white/20 overflow-hidden">
              <div id="dash-kpi-rate-bar" class="h-full rounded-full bg-emerald-300 transition-all duration-500" style="width: 0%"></div>
            </div>
            <div id="dash-kpi-top-sku" class="text-[10px] text-emerald-100/90 mt-1.5 truncate">Top SKU: WURKZ</div>
          </div>
        </div>

        <!-- 4. Interactive Product Portfolio Strip (Selected Cards Rotate to First!) -->
        <div class="space-y-2">
          <div class="flex items-center justify-between px-0.5">
            <div class="flex items-center gap-2">
              <span class="text-[11px] font-extrabold uppercase tracking-wider text-slate-500">Product Matchup Cards</span>
              <span id="dash-strip-count" class="px-2 py-0.5 rounded-full text-[10px] font-bold bg-slate-200/70 text-slate-600 tabular-nums">18 SKUs</span>
            </div>
            <span class="text-[10px] text-slate-400">Selected products rotate to first • Leader scaled to 10</span>
          </div>
          <div id="dash-product-cards" class="flex gap-2.5 overflow-x-auto pb-1.5 cmfb-scroll-strip snap-x"></div>
        </div>

        <!-- 5. Main Geospatial Workspace: Clean Live Map (9 cols) + Win/Lose Share (3 cols) -->
        <div class="grid grid-cols-1 xl:grid-cols-12 gap-4 items-start">

          <!-- Left 9 cols: Live Satellite / Street / Areas Map with District & Commune Lines inside Dealer -->
          <div class="xl:col-span-9 cmfb-dash-card overflow-hidden">
            <div class="px-4 py-2.5 border-b border-slate-100 flex flex-wrap items-center justify-between gap-2 bg-white">
              <div id="dash-map-legend" class="flex flex-wrap items-center gap-3 text-[11px] font-semibold text-slate-600">
                <span class="inline-flex items-center gap-1.5"><span class="w-2.5 h-2.5 rounded-full bg-red-600 ring-2 ring-red-200"></span>Emergency (&lt;5)</span>
                <span class="inline-flex items-center gap-1.5"><span class="w-2.5 h-2.5 rounded-full bg-amber-500 ring-2 ring-amber-200"></span>Critical (5–7)</span>
                <span class="text-slate-200">|</span>
                <span class="inline-flex items-center gap-1.5">
                  <img id="dash-legend-dealer-logo" src="__DEALER_LOGO_URI__" alt="Dealer" class="w-4 h-4 rounded-full border border-slate-200 bg-white object-contain p-[1px]" />
                  <span>Dealer Location</span>
                </span>
              </div>
              <span class="text-[10px] font-medium text-slate-400">Select Dealer to view District &amp; Commune boundaries</span>
            </div>

            <div id="dash-map-stage" class="relative w-full overflow-hidden bg-[#102838] select-none" style="aspect-ratio: 1320 / 820; min-height: 500px;">
              <canvas id="dash-map-canvas" width="1320" height="820" class="w-full h-full block cursor-grab active:cursor-grabbing"></canvas>

              <!-- Floating Top-Left Layer Switcher Pill -->
              <div class="absolute top-3.5 left-3.5 flex items-center gap-1 bg-white/95 backdrop-blur-md px-2 py-1.5 rounded-2xl border border-slate-200/90 shadow-lg z-10 text-xs font-semibold">
                <svg class="w-4 h-4 text-slate-500 ml-1 mr-0.5 shrink-0" fill="none" stroke="currentColor" stroke-width="2" viewBox="0 0 24 24">
                  <path stroke-linecap="round" stroke-linejoin="round" d="M12 2L2 7l10 5 10-5-10-5zM2 17l10 5 10-5M2 12l10 5 10-5"/>
                </svg>
                <button type="button" id="btn-layer-street" onclick="setDashMapLayer('street')"
                  class="px-2.5 py-1 rounded-xl text-slate-600 hover:text-slate-900 transition-colors cursor-pointer">Street</button>
                <button type="button" id="btn-layer-satellite" onclick="setDashMapLayer('satellite')"
                  class="px-2.5 py-1 rounded-xl bg-emerald-50 text-emerald-700 font-bold transition-colors cursor-pointer">Satellite</button>
                <button type="button" id="btn-layer-areas" onclick="setDashMapLayer('areas')"
                  class="px-2.5 py-1 rounded-xl text-slate-600 hover:text-slate-900 transition-colors cursor-pointer">Areas</button>
                <span class="w-px h-4 bg-slate-200 mx-0.5"></span>
                <label class="inline-flex items-center gap-1.5 px-2 py-1 text-slate-700 cursor-pointer select-none hover:text-emerald-700">
                  <input type="checkbox" id="dash-opt-dealers" checked onchange="renderDashMap()" class="accent-blue-600 rounded w-3.5 h-3.5 cursor-pointer" />
                  <span>Dealers</span>
                </label>
              </div>

              <!-- Floating Top-Right Zoom Controls -->
              <div class="absolute top-3.5 right-3.5 flex flex-col gap-1 bg-white/94 backdrop-blur-md p-1 rounded-2xl border border-slate-200/80 shadow-lg z-10">
                <button type="button" onclick="dashMapZoom(0.65)" title="Zoom In"
                  class="w-8 h-8 rounded-xl text-sm font-bold text-slate-700 hover:bg-emerald-50 hover:text-emerald-700 transition-colors cursor-pointer flex items-center justify-center">+</button>
                <button type="button" onclick="dashMapZoom(-0.65)" title="Zoom Out"
                  class="w-8 h-8 rounded-xl text-sm font-bold text-slate-700 hover:bg-emerald-50 hover:text-emerald-700 transition-colors cursor-pointer flex items-center justify-center">−</button>
                <div class="h-px bg-slate-200/70 mx-1"></div>
                <button type="button" onclick="dashMapReset()" title="Fit visible locations"
                  class="w-8 h-8 rounded-xl text-xs font-bold text-slate-600 hover:bg-emerald-50 hover:text-emerald-700 transition-colors cursor-pointer flex items-center justify-center">◎</button>
              </div>

              <!-- Bottom-Right Attribution Pill -->
              <div id="dash-map-credit" class="absolute bottom-2.5 right-3 px-2.5 py-1 rounded-lg bg-white/85 backdrop-blur-xs text-[10px] font-semibold text-slate-600 shadow-xs z-10">
                © Esri World Imagery • Cambodia KML
              </div>

              <!-- Hover Tooltip ONLY (clean on-hover, never drawn permanently over map) -->
              <div id="dash-map-tooltip" class="hidden pointer-events-none absolute z-20 max-w-[295px] rounded-2xl bg-slate-900/95 backdrop-blur-md text-white p-3 shadow-2xl border border-white/10 text-xs"></div>
            </div>
          </div>

          <!-- Right 3 cols: Win / Lose Share (%) -->
          <div class="xl:col-span-3 cmfb-dash-card p-4">
            <div class="flex items-center justify-between gap-2 pb-2.5 border-b border-slate-100">
              <h3 class="text-xs font-extrabold text-slate-900 tracking-tight">Win / Lose Share (%)</h3>
              <span id="dash-share-subtitle" class="text-[10px] font-semibold text-slate-400">Active SKUs</span>
            </div>
            <div id="dash-product-bars" class="mt-3 space-y-2.5 max-h-[470px] overflow-y-auto pr-1 cmfb-scroll-strip"></div>
          </div>
        </div>

        <!-- 6. Commune & Village Movement Risk Note (Emergency <5 | Critical 5-7 | Normal 8-10) -->
        <div class="cmfb-dash-card overflow-hidden">
          <div class="px-4 py-3.5 border-b border-slate-100 flex flex-wrap items-center justify-between gap-2 bg-white">
            <div>
              <h3 class="text-xs sm:text-sm font-extrabold text-slate-900 tracking-tight">Commune &amp; Village Movement Risk Notes</h3>
              <p class="text-[10px] text-slate-400 mt-0.5">Classified by Own Product Movement Rate vs Competitor: <strong class="text-red-600">&lt;5 Emergency</strong> • <strong class="text-amber-600">5–7 Critical</strong> • <strong class="text-[#008445]">8–10 Normal</strong></p>
            </div>
            <div id="dash-risk-pills" class="flex flex-wrap items-center gap-1.5 text-[10px] font-bold">
              <button type="button" onclick="setDashRiskFilter('ALL')" id="risk-pill-ALL" class="px-2.5 py-1 rounded-full bg-slate-900 text-white cursor-pointer transition-colors">All</button>
              <button type="button" onclick="setDashRiskFilter('EMERGENCY')" id="risk-pill-EMERGENCY" class="px-2.5 py-1 rounded-full bg-red-50 text-red-700 border border-red-200 cursor-pointer transition-colors">🔴 Emergency (&lt;5): <span id="risk-cnt-emergency">0</span></button>
              <button type="button" onclick="setDashRiskFilter('CRITICAL')" id="risk-pill-CRITICAL" class="px-2.5 py-1 rounded-full bg-amber-50 text-amber-700 border border-amber-200 cursor-pointer transition-colors">🟠 Critical (5–7): <span id="risk-cnt-critical">0</span></button>
              <button type="button" onclick="setDashRiskFilter('NORMAL')" id="risk-pill-NORMAL" class="px-2.5 py-1 rounded-full bg-emerald-50 text-emerald-700 border border-emerald-200 cursor-pointer transition-colors">🟢 Normal (8–10): <span id="risk-cnt-normal">0</span></button>
            </div>
          </div>
          <div id="dash-risk-notes-grid" class="p-4 grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-2.5 max-h-[320px] overflow-y-auto cmfb-scroll-strip bg-slate-50/40"></div>
        </div>

        <!-- 7. History Movement Rate — Last Week vs Current Week (Exact 6 Columns Requested) -->
        <div class="cmfb-dash-card overflow-hidden">
          <div class="px-4 py-3.5 border-b border-slate-100 flex flex-wrap items-center justify-between gap-2 bg-white">
            <div>
              <h3 class="text-xs sm:text-sm font-extrabold text-slate-900 tracking-tight">History Movement Rate — Last Week vs Current Week</h3>
              <p class="text-[10px] text-slate-400 mt-0.5">Own Product vs Flexible Competitor • Base-10 Integer Movement (Small Red vs Big <span style="color:#008445;font-weight:800;">#008445</span>) • Outlet Visits LW vs CW</p>
            </div>
            <div class="flex items-center gap-2">
              <span id="dash-visit-wow-badge" class="px-2.5 py-1 rounded-full text-[10px] font-bold bg-emerald-50 text-emerald-700 border border-emerald-200/70 tabular-nums">Visits: LW 424 → CW 500</span>
              <span id="dash-hist-move-badge" class="px-2.5 py-1 rounded-full text-[10px] font-bold bg-slate-100 text-slate-600 tabular-nums">LW vs CW</span>
            </div>
          </div>
          <div class="overflow-x-auto max-h-[420px] overflow-y-auto cmfb-scroll-strip">
            <table class="w-full text-xs text-left border-collapse">
              <thead class="sticky top-0 z-10 bg-slate-50/95 backdrop-blur-xs text-[10px] uppercase tracking-wider text-slate-400 border-b border-slate-100">
                <tr>
                  <th class="py-2.5 pl-4 pr-2 font-bold">Own Product</th>
                  <th class="py-2.5 px-2 text-center font-bold">Last Movement</th>
                  <th class="py-2.5 px-2 text-center font-bold">Current Movement</th>
                  <th class="py-2.5 px-2 font-bold">Competitor</th>
                  <th class="py-2.5 px-2 text-center font-bold">Last Week Outlet Visit</th>
                  <th class="py-2.5 pl-2 pr-4 text-center font-bold">Current Week Outlet Visit</th>
                </tr>
              </thead>
              <tbody id="dash-history-movement-tbody" class="divide-y divide-slate-100/90"></tbody>
            </table>
          </div>
        </div>

      </div>
    </section>"""


NEW_MAP_DASHBOARD_JS_TEMPLATE = r"""    // ==================== VIEW 4: LIVE SATELLITE / STREET / KML AREAS MAP & ANALYTICS CONTROLLER ====================
    const DEALER_STATIONS_GPS = __DEALER_STATIONS_JSON__;
    const KML_COMMUNES_BY_DEALER = __KML_COMMUNES_JSON__;
    const CMFB_DEALER_LOGO_URI = "__DEALER_LOGO_URI__";
    const _dealerLogoImg = new Image();
    _dealerLogoImg.onload = () => { if (typeof renderDashMap === "function") renderDashMap(); };
    if (CMFB_DEALER_LOGO_URI) _dealerLogoImg.src = CMFB_DEALER_LOGO_URI;

    // STRICT GT SURVEY FORM PRODUCTS & COMPETITORS ONLY (18 Own SKUs — Zero ORD, Zero NCP, Zero external brands)
    const ALL_CMFB_PRODUCTS = [
      { idx: 0,  key: "cb_lite",            cmfb: "CB LITE",               comps: ["GB SNOW", "HANUMAN LITE", "Krud LITE"],                       cat: "BEER",     baseCw: 7,  baseLw: 6, baseComp: 10, baseWinRate: 0.42, baseTieRate: 0.06 },
      { idx: 1,  key: "cbc_44",             cmfb: "CBC 4.4",               comps: ["GB Original"],                                                cat: "BEER",     baseCw: 7,  baseLw: 6, baseComp: 8,  baseWinRate: 0.45, baseTieRate: 0.10 },
      { idx: 2,  key: "cb_original",        cmfb: "CB Original",           comps: ["GB Original"],                                                cat: "BEER",     baseCw: 8,  baseLw: 7, baseComp: 8,  baseWinRate: 0.50, baseTieRate: 0.10 },
      { idx: 3,  key: "cb_black",           cmfb: "CB BLACK",              comps: ["Hanuman Black"],                                              cat: "BEER",     baseCw: 6,  baseLw: 6, baseComp: 9,  baseWinRate: 0.36, baseTieRate: 0.10 },
      { idx: 4,  key: "wurkz",              cmfb: "WURKZ",                 comps: ["Boostrong", "Super Boostrong", "King Kong", "Krud ED", "AIRA"], cat: "BEVERAGE", baseCw: 10, baseLw: 9, baseComp: 9,  baseWinRate: 0.59, baseTieRate: 0.06 },
      { idx: 5,  key: "exprez_can",         cmfb: "EXPREZ Can",            comps: ["Idol Can 330ml", "Sting Can 330ml"],                          cat: "BEVERAGE", baseCw: 10, baseLw: 9, baseComp: 8,  baseWinRate: 0.57, baseTieRate: 0.06 },
      { idx: 6,  key: "exprez_melon",       cmfb: "EXPREZ Melon",          comps: ["Sting Can 330ml", "Idol Can 330ml"],                          cat: "BEVERAGE", baseCw: 9,  baseLw: 8, baseComp: 7,  baseWinRate: 0.62, baseTieRate: 0.08 },
      { idx: 7,  key: "cambodia_ed",        cmfb: "CAMBODIA ED",           comps: ["Boostrong", "Super Boostrong", "King Kong", "Krud ED", "AIRA"], cat: "BEVERAGE", baseCw: 9,  baseLw: 8, baseComp: 6,  baseWinRate: 0.71, baseTieRate: 0.08 },
      { idx: 8,  key: "dazz",               cmfb: "DAZZ",                  comps: ["BACCHUSE", "Dragon"],                                         cat: "BEVERAGE", baseCw: 8,  baseLw: 8, baseComp: 9,  baseWinRate: 0.39, baseTieRate: 0.08 },
      { idx: 9,  key: "dazz_zero",          cmfb: "DAZZ Zero Sugar",       comps: ["BACCHUSE Sugar Free"],                                        cat: "BEVERAGE", baseCw: 8,  baseLw: 7, baseComp: 9,  baseWinRate: 0.37, baseTieRate: 0.10 },
      { idx: 10, key: "wurkz_ice",          cmfb: "Wurkz Ice",             comps: ["Champion", "King Kong Ice", "Krud Ice"],                      cat: "BEVERAGE", baseCw: 7,  baseLw: 6, baseComp: 9,  baseWinRate: 0.33, baseTieRate: 0.10 },
      { idx: 11, key: "ize_pet_300",        cmfb: "IZE PET 300ml Flavour", comps: ["POP Z Flavour", "V Cola 350ml"],                              cat: "BEVERAGE", baseCw: 9,  baseLw: 8, baseComp: 5,  baseWinRate: 0.74, baseTieRate: 0.08 },
      { idx: 12, key: "ize_cola_1500",      cmfb: "IZE COLA PET 1.5L",     comps: ["Coca 1.5L", "Big Cola 3L"],                                   cat: "BEVERAGE", baseCw: 8,  baseLw: 8, baseComp: 8,  baseWinRate: 0.56, baseTieRate: 0.10 },
      { idx: 13, key: "ize_cola_500",       cmfb: "IZE COLA 500ml",        comps: ["Coca 650ml"],                                                 cat: "BEVERAGE", baseCw: 9,  baseLw: 8, baseComp: 7,  baseWinRate: 0.65, baseTieRate: 0.08 },
      { idx: 14, key: "cambodia_cola",      cmfb: "CAMBODIA COLA",         comps: ["Coca Cola 330ml"],                                            cat: "BEVERAGE", baseCw: 7,  baseLw: 6, baseComp: 9,  baseWinRate: 0.30, baseTieRate: 0.08 },
      { idx: 15, key: "cambodia_sport_500", cmfb: "CAMBODIA Sport 500ml",  comps: ["Pocari Sweat", "V-Active Sport"],                             cat: "BEVERAGE", baseCw: 9,  baseLw: 8, baseComp: 6,  baseWinRate: 0.68, baseTieRate: 0.08 },
      { idx: 16, key: "cambodia_water_500", cmfb: "CAMBODIA WATER 500ml",  comps: ["Vital 500mL", "Provida 500mL", "Ganzberg 500ml", "Hitech 500mL"],   cat: "WATER", baseCw: 7, baseLw: 7, baseComp: 10, baseWinRate: 0.34, baseTieRate: 0.06 },
      { idx: 17, key: "cambodia_water_1500",cmfb: "CAMBODIA WATER 1500ml", comps: ["Vital 1500mL", "Provida 1500mL", "Ganzberg 1500ml", "Hitech 1500mL"], cat: "WATER", baseCw: 9, baseLw: 8, baseComp: 10, baseWinRate: 0.48, baseTieRate: 0.08 }
    ];

    function normalizeBase10Pair(ownVal, compVal) {
      const o = Math.max(0, Number(ownVal) || 0);
      const c = Math.max(0, Number(compVal) || 0);
      const m = Math.max(o, c);
      if (m <= 0) return [0, 0];
      return [Math.round((o / m) * 10), Math.round((c / m) * 10)];
    }

    // Format Base-10 movement pair: losing/smaller in small Red, winning/larger (10) in Big #008445
    function formatStyledMovementPair(ownScore, compScore) {
      if (ownScore > compScore) {
        return `<span class="text-sm font-black tabular-nums" style="color:#008445">${ownScore}</span><span class="text-slate-300 mx-1 font-bold">:</span><span class="text-[10px] font-bold text-red-600 tabular-nums">${compScore}</span>`;
      }
      if (ownScore < compScore) {
        return `<span class="text-[10px] font-bold text-red-600 tabular-nums">${ownScore}</span><span class="text-slate-300 mx-1 font-bold">:</span><span class="text-sm font-black tabular-nums" style="color:#008445">${compScore}</span>`;
      }
      return `<span class="text-sm font-black tabular-nums" style="color:#008445">${ownScore}</span><span class="text-slate-300 mx-1 font-bold">:</span><span class="text-sm font-black tabular-nums" style="color:#008445">${compScore}</span>`;
    }

    function classifySeverity(ownScore) {
      if (ownScore < 5) return "EMERGENCY";
      if (ownScore <= 7) return "CRITICAL";
      return "NORMAL";
    }

    const ALL_REGIONS = ["R1", "R2", "R3", "R4", "R5", "R6", "R7", "R8"];
    const ALL_CATEGORIES = ["BEER", "BEVERAGE", "WATER"];
    const AREA_FILLS = ["#e2eadb", "#dde9dd", "#e7eddc", "#d7e5d9", "#e8ecdf", "#e1e8de", "#e0e9d5", "#e3e8d6"];
    const VILLAGE_POOL = ["Phum 1", "Phum 2", "Phum Kandal", "Phum Thmei", "Phum Prey", "Phum Boeung", "Phum Spean", "Phum Chrey"];

    const dashMapState = {
      source: "template",
      regions: new Set(),
      dealers: new Set(),
      provinces: new Set(),
      categories: new Set(),
      products: new Set(),
      riskFilter: "ALL",       // "ALL" | "EMERGENCY" | "CRITICAL" | "NORMAL"
      mapLayer: "satellite",
      centerLat: 12.56,
      centerLon: 104.95,
      zoomLevel: 7.35,
      dragging: false,
      lastX: 0,
      lastY: 0,
      selectedId: null,
      hoveredId: null,
      renderedPins: [],
      renderedStations: [],
      initialized: false
    };

    // ==================== WEB MERCATOR SLIPPY TILE ENGINE ====================
    const _tileCache = new Map();
    let _tileRenderScheduled = false;

    function lonToWorldX(lon, z) { return ((lon + 180) / 360) * 256 * Math.pow(2, z); }
    function latToWorldY(lat, z) {
      const rad = Math.max(-85, Math.min(85, lat)) * Math.PI / 180;
      return ((1 - Math.log(Math.tan(rad) + 1 / Math.cos(rad)) / Math.PI) / 2) * 256 * Math.pow(2, z);
    }
    function worldXToLon(wx, z) { return (wx / (256 * Math.pow(2, z))) * 360 - 180; }
    function worldYToLat(wy, z) {
      const n = Math.PI - (2 * Math.PI * wy) / (256 * Math.pow(2, z));
      return (180 / Math.PI) * Math.atan(0.5 * (Math.exp(n) - Math.exp(-n)));
    }
    function getTileUrl(layer, z, x, y) {
      return layer === "satellite"
        ? `https://server.arcgisonline.com/ArcGIS/rest/services/World_Imagery/MapServer/tile/${z}/${y}/${x}`
        : `https://tile.openstreetmap.org/${z}/${x}/${y}.png`;
    }
    function requestSlippyTile(layer, z, x, y) {
      const key = `${layer}:${z}:${x}:${y}`;
      const existing = _tileCache.get(key);
      if (existing) return existing;
      const entry = { img: new Image(), status: "loading" };
      entry.img.crossOrigin = "anonymous";
      entry.img.referrerPolicy = "strict-origin-when-cross-origin";
      entry.img.onload = () => {
        entry.status = "ok";
        if (!_tileRenderScheduled) {
          _tileRenderScheduled = true;
          requestAnimationFrame(() => { _tileRenderScheduled = false; renderDashMap(); });
        }
      };
      entry.img.onerror = () => { entry.status = "err"; };
      entry.img.src = getTileUrl(layer, z, x, y);
      if (_tileCache.size > 400) _tileCache.delete(_tileCache.keys().next().value);
      _tileCache.set(key, entry);
      return entry;
    }

    function dashHash(seed) {
      let x = Math.sin(seed * 9301 + 49297) * 233280;
      return x - Math.floor(x);
    }

    let _decodedKmlCache = null;
    function decodeKmlTerritories() {
      if (_decodedKmlCache) return _decodedKmlCache;
      if (typeof KML_TERRITORIES === "undefined" || !KML_TERRITORIES) return { dealers: [], provinces: [] };
      const scale = KML_TERRITORIES.scale || 1000;
      const unpackRings = (flatRings) => {
        let minLon = Infinity, minLat = Infinity, maxLon = -Infinity, maxLat = -Infinity, bestRing = null;
        const rings = (flatRings || []).map(flat => {
          const pts = [];
          for (let i = 0; i < flat.length; i += 2) {
            const lon = flat[i] / scale, lat = flat[i + 1] / scale;
            pts.push([lon, lat]);
            if (lon < minLon) minLon = lon; if (lon > maxLon) maxLon = lon;
            if (lat < minLat) minLat = lat; if (lat > maxLat) maxLat = lat;
          }
          if (!bestRing || pts.length > bestRing.length) bestRing = pts;
          return pts;
        }).filter(r => r.length >= 3);
        let cx = (minLon + maxLon) / 2, cy = (minLat + maxLat) / 2;
        if (bestRing && bestRing.length >= 3) {
          let sx = 0, sy = 0; bestRing.forEach(p => { sx += p[0]; sy += p[1]; });
          cx = sx / bestRing.length; cy = sy / bestRing.length;
        }
        return { rings, bbox: [minLon, minLat, maxLon, maxLat], label: [cx, cy] };
      };
      const stationByCode = {};
      (DEALER_STATIONS_GPS || []).forEach(s => { stationByCode[s.dealer] = s; });

      const dealers = (KML_TERRITORIES.dealers || []).map((item, idx) => {
        if (!Array.isArray(item)) return item;
        const [code, region, provList, flatRings] = item;
        const geo = unpackRings(flatRings);
        const provinces = Array.isArray(provList) ? provList : [String(provList || "Phnom Penh")];
        const st = stationByCode[String(code)];
        return {
          idx, code: String(code), region: String(region), province: provinces[0] || "Phnom Penh", provinces,
          rings: geo.rings, bbox: geo.bbox, label: geo.label,
          stationLat: st ? st.lat : geo.label[1], stationLon: st ? st.lon : geo.label[0], hasCsvStation: !!st
        };
      });
      const provinces = (KML_TERRITORIES.provinces || []).map((item, idx) => {
        if (!Array.isArray(item)) return item;
        const [name, flatRings] = item;
        const geo = unpackRings(flatRings);
        return { idx, name: String(name), rings: geo.rings, bbox: geo.bbox, label: geo.label };
      });
      _decodedKmlCache = { dealers, provinces };
      return _decodedKmlCache;
    }

    const _decodedCommunesByDealer = {};
    function getDealerCommunes(dealerCode) {
      if (_decodedCommunesByDealer[dealerCode]) return _decodedCommunesByDealer[dealerCode];
      const raw = (KML_COMMUNES_BY_DEALER && KML_COMMUNES_BY_DEALER[dealerCode]) ? KML_COMMUNES_BY_DEALER[dealerCode] : [];
      const decoded = raw.map(([commune, district, flat]) => {
        const pts = [];
        let sx = 0, sy = 0;
        for (let i = 0; i < flat.length; i += 2) {
          const lon = flat[i] / 1000, lat = flat[i + 1] / 1000;
          pts.push([lon, lat]);
          sx += lon; sy += lat;
        }
        return {
          commune, district,
          ring: pts,
          label: pts.length ? [sx / pts.length, sy / pts.length] : [104.9, 11.5]
        };
      }).filter(c => c.ring.length >= 3);
      _decodedCommunesByDealer[dealerCode] = decoded;
      return decoded;
    }

    function getKmlDealersList() { return decodeKmlTerritories().dealers; }
    function getKmlProvincesList() { return decodeKmlTerritories().provinces; }

    function pointInRing(lon, lat, ring) {
      let inside = false;
      for (let i = 0, j = ring.length - 1; i < ring.length; j = i++) {
        const xi = ring[i][0], yi = ring[i][1], xj = ring[j][0], yj = ring[j][1];
        const intersect = ((yi > lat) !== (yj > lat)) && (lon < (xj - xi) * (lat - yi) / ((yj - yi) || 1e-9) + xi);
        if (intersect) inside = !inside;
      }
      return inside;
    }
    function pointInRings(lon, lat, rings) {
      for (let i = 0; i < rings.length; i++) if (pointInRing(lon, lat, rings[i])) return true;
      return false;
    }

    function getCategoryProducts() {
      return dashMapState.categories.size > 0
        ? ALL_CMFB_PRODUCTS.filter(p => dashMapState.categories.has(p.cat))
        : ALL_CMFB_PRODUCTS;
    }

    function getActiveProducts() {
      const catProds = getCategoryProducts();
      if (dashMapState.products.size > 0) {
        const order = [...dashMapState.products];
        const chosen = order.map(k => catProds.find(p => String(p.idx) === String(k))).filter(Boolean);
        return chosen.length ? chosen : catProds;
      }
      return catProds;
    }

    // ==================== MULTI-SELECT POPOVER SYSTEM ====================
    function getMsAvailableOptions(kind) {
      const dealers = getKmlDealersList();
      const provinces = getKmlProvincesList();
      if (kind === "region") return ALL_REGIONS.map(r => ({ value: r, label: r }));
      if (kind === "dealer") {
        return dealers
          .filter(d => (dashMapState.regions.size === 0 || dashMapState.regions.has(d.region))
                    && (dashMapState.provinces.size === 0 || d.provinces.some(pn => dashMapState.provinces.has(pn))))
          .sort((a, b) => a.code.localeCompare(b.code))
          .map(d => ({ value: d.code, label: d.code, sub: d.region }));
      }
      if (kind === "province") {
        const allowed = new Set();
        dealers
          .filter(d => (dashMapState.regions.size === 0 || dashMapState.regions.has(d.region))
                    && (dashMapState.dealers.size === 0 || dashMapState.dealers.has(d.code)))
          .forEach(d => d.provinces.forEach(pn => allowed.add(pn)));
        return provinces
          .filter(p => (dashMapState.regions.size === 0 && dashMapState.dealers.size === 0) || allowed.has(p.name))
          .sort((a, b) => a.name.localeCompare(b.name))
          .map(p => ({ value: p.name, label: p.name }));
      }
      if (kind === "category") return ALL_CATEGORIES.map(c => ({ value: c, label: c }));
      if (kind === "product") return getCategoryProducts().map(p => ({ value: String(p.idx), label: p.cmfb, sub: p.cat }));
      return [];
    }

    function getMsSet(kind) {
      if (kind === "region") return dashMapState.regions;
      if (kind === "dealer") return dashMapState.dealers;
      if (kind === "province") return dashMapState.provinces;
      if (kind === "category") return dashMapState.categories;
      return dashMapState.products;
    }

    function closeAllMsPopovers(exceptKind = null) {
      ["region", "dealer", "province", "category", "product"].forEach(k => {
        if (k === exceptKind) return;
        const pop = document.getElementById("ms-pop-" + k);
        if (pop) pop.classList.add("hidden");
      });
    }

    function toggleMsDropdown(kind, evt) {
      if (evt) evt.stopPropagation();
      const pop = document.getElementById("ms-pop-" + kind);
      if (!pop) return;
      const willOpen = pop.classList.contains("hidden");
      closeAllMsPopovers(willOpen ? kind : null);
      if (willOpen) { renderMsList(kind); pop.classList.remove("hidden"); }
      else pop.classList.add("hidden");
    }

    function renderMsList(kind) {
      const host = document.getElementById("ms-list-" + kind);
      if (!host) return;
      const searchEl = document.getElementById("ms-search-" + kind);
      const q = (searchEl ? searchEl.value : "").trim().toLowerCase();
      const opts = getMsAvailableOptions(kind).filter(o => !q || o.label.toLowerCase().includes(q) || (o.sub && o.sub.toLowerCase().includes(q)));
      const selSet = getMsSet(kind);
      if (!opts.length) { host.innerHTML = `<div class="py-3 text-center text-[11px] text-slate-400">No matches</div>`; return; }

      host.innerHTML = opts.map(o => {
        const checked = selSet.has(o.value);
        const safeVal = o.value.replace(/'/g, "\\'");
        return `
          <label class="flex items-center justify-between gap-2 px-2 py-1.5 rounded-lg text-[11px] cursor-pointer transition-colors ${checked ? "bg-emerald-50 text-emerald-800 font-bold" : "text-slate-700 hover:bg-slate-50"}">
            <span class="flex items-center gap-2 min-w-0">
              <input type="checkbox" ${checked ? "checked" : ""} onchange="msToggleItem('${kind}', '${safeVal}')"
                class="accent-emerald-600 rounded w-3.5 h-3.5 cursor-pointer shrink-0" />
              <span class="truncate">${o.label}</span>
            </span>
            ${o.sub ? `<span class="text-[9px] font-bold text-slate-400 shrink-0">${o.sub}</span>` : ""}
          </label>`;
      }).join("");
    }

    function updateMsButtonLabels() {
      [
        { kind: "region",   allText: "All" },
        { kind: "dealer",   allText: null },
        { kind: "province", allText: null },
        { kind: "category", allText: "All" },
        { kind: "product",  allText: null }
      ].forEach(({ kind, allText }) => {
        const lbl = document.getElementById("ms-lbl-" + kind);
        const btn = document.getElementById("ms-btn-" + kind);
        if (!lbl) return;
        const opts = getMsAvailableOptions(kind);
        const set = getMsSet(kind);
        const validVals = new Set(opts.map(o => o.value));
        [...set].forEach(v => { if (!validVals.has(v)) set.delete(v); });

        if (set.size === 0) {
          lbl.textContent = allText || `All (${opts.length})`;
          if (btn) btn.classList.remove("border-emerald-500", "bg-emerald-50/50", "text-emerald-800");
        } else {
          const labels = [...set].map(v => opts.find(o => o.value === v)?.label || v);
          lbl.textContent = labels.length <= 2 ? labels.join(", ") : `${labels.slice(0, 2).join(", ")} +${labels.length - 2}`;
          if (btn) btn.classList.add("border-emerald-500", "bg-emerald-50/50", "text-emerald-800");
        }
      });
    }

    function msToggleItem(kind, val) {
      const set = getMsSet(kind);
      if (set.has(val)) set.delete(val);
      else set.add(val);
      onMsFilterChanged(kind);
    }

    function msSelectAll(kind) { getMsSet(kind).clear(); onMsFilterChanged(kind); }
    function msClear(kind) { getMsSet(kind).clear(); onMsFilterChanged(kind); }

    function onMsFilterChanged(kind) {
      updateMsButtonLabels();
      renderMsList(kind);
      if (kind === "region" || kind === "dealer" || kind === "province") {
        dashMapState.selectedId = null;
        autoFitDashMapToSelection();
      }
      renderDashMapDashboard();
    }

    function setDashProduct(prodKey) {
      if (prodKey === "all") dashMapState.products.clear();
      else {
        const k = String(prodKey);
        if (dashMapState.products.has(k)) dashMapState.products.delete(k);
        else dashMapState.products.add(k);
      }
      updateMsButtonLabels();
      renderDashMapDashboard();
      const strip = document.getElementById("dash-product-cards");
      if (strip) strip.scrollTo({ left: 0, behavior: "smooth" });
    }

    function setDashRiskFilter(level) {
      dashMapState.riskFilter = level;
      ["ALL", "EMERGENCY", "CRITICAL", "NORMAL"].forEach(k => {
        const b = document.getElementById("risk-pill-" + k);
        if (!b) return;
        if (k === level) b.classList.add("ring-2", "ring-offset-1", "ring-slate-400");
        else b.classList.remove("ring-2", "ring-offset-1", "ring-slate-400");
      });
      renderDashMapDashboard();
    }

    function resetDashAllFilters() {
      dashMapState.regions.clear();
      dashMapState.dealers.clear();
      dashMapState.provinces.clear();
      dashMapState.categories.clear();
      dashMapState.products.clear();
      dashMapState.riskFilter = "ALL";
      dashMapState.selectedId = null;
      dashMapState.centerLat = 12.56;
      dashMapState.centerLon = 104.95;
      dashMapState.zoomLevel = 7.35;
      closeAllMsPopovers();
      updateMsButtonLabels();
      renderDashMapDashboard();
    }

    function setDashMapLayer(layer) {
      dashMapState.mapLayer = layer;
      ["street", "satellite", "areas"].forEach(l => {
        const b = document.getElementById("btn-layer-" + l);
        if (!b) return;
        b.className = l === layer
          ? "px-2.5 py-1 rounded-xl bg-emerald-50 text-emerald-700 font-bold transition-colors cursor-pointer"
          : "px-2.5 py-1 rounded-xl text-slate-600 hover:text-slate-900 transition-colors cursor-pointer";
      });
      const credit = document.getElementById("dash-map-credit");
      if (credit) {
        credit.textContent = layer === "satellite" ? "© Esri World Imagery • Cambodia KML"
          : (layer === "street" ? "© OpenStreetMap contributors • Cambodia KML" : "Cambodia KML Territories • 65 Dealers");
      }
      renderDashMap();
    }

    function onDashSourceChange(val) {
      dashMapState.source = val;
      dashMapState.selectedId = null;
      renderDashMapDashboard();
    }

    function buildDashOutletsDataset() {
      if (dashMapState.source === "live") {
        const weekRows = (typeof getCurrentWeekHistory === "function") ? getCurrentWeekHistory() : [];
        if (weekRows.length > 0) {
          const provCenters = {};
          getKmlProvincesList().forEach(p => { provCenters[p.name] = p.label; });
          const dealerCenters = {};
          getKmlDealersList().forEach(d => { dealerCenters[d.code] = d; });
          const scoreMove = (v) => v === "fast" ? 10 : (v === "available" ? 6 : 2);

          return weekRows.map((row, idx) => {
            const p = row.payload || {};
            const dCode = row.dealer || "CA1";
            const dMeta = dealerCenters[dCode];
            const reg = row.region || (dMeta ? dMeta.region : "R1");
            const provName = (dMeta && dMeta.province) ? dMeta.province : "Phnom Penh";
            const comms = getDealerCommunes(dCode);
            const cObj = comms.length ? comms[idx % comms.length] : null;
            const center = cObj ? cObj.label : ((dMeta && dMeta.label) ? dMeta.label : (provCenters[provName] || [104.916, 11.556]));
            const lat = Number(p.lat) || center[1];
            const lon = Number(p.lon) || center[0];

            const scores = [], cwMove = [], lwMove = [], compScoresByProd = [], topCompName = [], compCwMove = [], lwCompMove = [];
            ALL_CMFB_PRODUCTS.forEach((prod, pi) => {
              const r = dashHash((idx + 1) * 31 + pi * 17);
              const rawOwn = prod.key === "cb_lite" ? scoreMove(p["fresh_cb_lite_ord_move"])
                : prod.key === "cambodia_water_500" ? scoreMove(p["fresh_cambodia_water_500_move"])
                : prod.key === "exprez_can" ? scoreMove(p["fresh_exprez_can_330_move"])
                : prod.key === "wurkz" ? scoreMove(p["fresh_wurkz_move"])
                : Math.min(10, Math.max(2, Math.round(prod.baseCw + (r - 0.5) * 6)));
              const cScores = prod.comps.map((cn, ci) => {
                const rc = dashHash((idx + 3) * 19 + pi * 13 + ci * 29);
                return Math.min(10, Math.max(2, Math.round(prod.baseComp + (rc - 0.5) * 4)));
              });
              let bestCi = 0;
              for (let ci = 1; ci < cScores.length; ci++) if (cScores[ci] > cScores[bestCi]) bestCi = ci;
              const [nOwn, nComp] = normalizeBase10Pair(rawOwn, cScores[bestCi]);
              const [lwOwn, lwComp] = normalizeBase10Pair(Math.max(2, nOwn - 1), Math.max(2, nComp));
              cwMove.push(nOwn); lwMove.push(lwOwn); compCwMove.push(nComp); lwCompMove.push(lwComp);
              compScoresByProd.push(cScores);
              topCompName.push(prod.comps[bestCi]);
              scores.push(nOwn > nComp ? "win" : (nOwn < nComp ? "lose" : "tie"));
            });

            return {
              id: row.id || ("LIVE-" + idx),
              name: row.outlet || ("Outlet " + (idx + 1)),
              region: reg, dealer: dCode, province: provName,
              district: cObj ? cObj.district : provName,
              commune: cObj ? cObj.commune : "Sangkat Kandal",
              village: VILLAGE_POOL[idx % VILLAGE_POOL.length],
              channel: row.channel || "GT",
              lat, lon, date: row.date || "Current Week",
              lwVisited: idx % 5 !== 0,
              scores, cwMove, lwMove, compCwMove, lwCompMove, compScoresByProd, topCompName
            };
          });
        }
      }

      if (window._cmfb500OutletsCacheV2) return window._cmfb500OutletsCacheV2;
      const dealers = getKmlDealersList();
      if (!dealers.length) return [];

      const regionWeight = { R1: 11, R2: 8, R3: 8, R4: 8, R5: 8, R6: 8, R7: 6, R8: 6 };
      const rawWeights = dealers.map(d => regionWeight[d.region] || 7);
      const sumW = rawWeights.reduce((a, b) => a + b, 0);
      const TARGET_TOTAL = 500;
      const counts = rawWeights.map(w => Math.max(4, Math.floor((w / sumW) * TARGET_TOTAL)));
      let diff = TARGET_TOTAL - counts.reduce((a, b) => a + b, 0);
      let cursor = 0;
      while (diff > 0) { counts[cursor % counts.length]++; diff--; cursor++; }
      while (diff < 0) {
        const i = cursor % counts.length;
        if (counts[i] > 4) { counts[i]--; diff++; }
        cursor++;
      }

      const regionBias = { R1: +1, R2: +1, R3: 0, R4: -1, R5: -1, R6: +1, R7: 0, R8: 0 };
      const regionCompShift = { R1: 0, R2: 1, R3: 1, R4: 2, R5: 1, R6: 0, R7: 2, R8: 1 };
      const shopPrefixes = [
        "តូប សុខា", "ដេប៉ូ ហេង ហេង", "ហាង ស្រីនីន", "តូប មរកត", "ដេប៉ូ រតនា",
        "ហាង ចំរើន", "តូប បុប្ផា", "ហាង ពិសិដ្ឋ", "ដេប៉ូ វិបុល", "តូប ស្រីមុំ",
        "ហាង ដារ៉ា", "តូប ចន្ទ្រា", "ដេប៉ូ សំណាង", "ហាង គឹមសាន", "តូប លីដា"
      ];
      const channels = ["Drink Shop", "Drink Shop", "Drink Shop", "Wholesale", "Wet Market", "Trolley"];

      const outlets = [];
      let globalIdx = 0;

      dealers.forEach((d, dIdx) => {
        const nOut = counts[dIdx];
        const comms = getDealerCommunes(d.code);
        const [minLon, minLat, maxLon, maxLat] = d.bbox;
        const spanLon = Math.max(0.015, maxLon - minLon);
        const spanLat = Math.max(0.015, maxLat - minLat);
        const rBias = regionBias[d.region] || 0;
        const cShift = (regionCompShift[d.region] || 0) + (dIdx % 2);

        for (let k = 0; k < nOut; k++) {
          globalIdx++;
          const seedBase = (dIdx + 1) * 137 + (k + 1) * 29;
          let lon = d.label[0], lat = d.label[1], placed = false;
          for (let attempt = 0; attempt < 24; attempt++) {
            const rx = dashHash(seedBase + attempt * 7.3);
            const ry = dashHash(seedBase + attempt * 13.7 + 91);
            const cLon = minLon + (0.08 + rx * 0.84) * spanLon;
            const cLat = minLat + (0.08 + ry * 0.84) * spanLat;
            if (pointInRings(cLon, cLat, d.rings)) { lon = cLon; lat = cLat; placed = true; break; }
          }
          if (!placed) {
            const ang = (k * 2.39996 + dIdx) % (Math.PI * 2);
            const rad = 0.08 + (k % 4) * 0.05;
            lon = d.label[0] + Math.cos(ang) * spanLon * rad;
            lat = d.label[1] + Math.sin(ang) * spanLat * rad;
          }

          // Match outlet to its REAL KML Commune & District inside this dealer!
          let matchedComm = null;
          for (let ci = 0; ci < comms.length; ci++) {
            if (pointInRing(lon, lat, comms[ci].ring)) { matchedComm = comms[ci]; break; }
          }
          if (!matchedComm && comms.length) {
            matchedComm = comms[k % comms.length];
          }

          const scores = [], cwMove = [], lwMove = [], compCwMove = [], lwCompMove = [], compScoresByProd = [], topCompName = [];
          ALL_CMFB_PRODUCTS.forEach((prod, pi) => {
            const r1 = dashHash(seedBase * 1.7 + (pi + 1) * 19.3);
            const r2 = dashHash(seedBase * 2.3 + (pi + 5) * 11.9);
            const adjWin = Math.min(0.88, Math.max(0.14, prod.baseWinRate + rBias * 0.12));
            const adjTie = prod.baseTieRate;
            const outcome = r1 < adjWin ? "win" : (r1 < adjWin + adjTie ? "tie" : "lose");

            const dominantCi = (cShift + pi) % prod.comps.length;
            const cScores = prod.comps.map((cn, ci) => {
              const rc = dashHash(seedBase * 1.3 + pi * 17 + ci * 31);
              const bonus = (ci === dominantCi) ? 1.5 : -0.5;
              return Math.min(10, Math.max(3, Math.round(prod.baseComp - rBias * 0.4 + bonus + (rc - 0.5) * 2.6)));
            });
            let bestCi = 0;
            for (let ci = 1; ci < cScores.length; ci++) if (cScores[ci] > cScores[bestCi]) bestCi = ci;
            let rawComp = cScores[bestCi];
            let rawOwn;

            if (outcome === "win") {
              rawOwn = 10;
              rawComp = Math.min(9, Math.max(4, Math.round(rawComp - (r2 * 2))));
              cScores[bestCi] = rawComp;
            } else if (outcome === "lose") {
              // Spread losses cleanly across Emergency (<5: 3-4) and Critical (5-7) so Risk Notes are realistic!
              rawComp = 10;
              cScores[bestCi] = 10;
              rawOwn = (r2 < 0.36) ? (3 + Math.floor(r2 * 4)) : (5 + Math.floor((r2 - 0.36) * 4.6));
              rawOwn = Math.min(7, Math.max(3, rawOwn));
            } else {
              rawOwn = 10; rawComp = 10; cScores[bestCi] = 10;
            }

            const [nOwn, nComp] = normalizeBase10Pair(rawOwn, rawComp);
            const lwRawOwn = Math.min(10, Math.max(2, Math.round(nOwn - (prod.baseCw - prod.baseLw) + (r2 < 0.3 ? 1 : 0))));
            const [lwOwn, lwComp] = normalizeBase10Pair(lwRawOwn, Math.max(4, nComp));

            scores.push(nOwn > nComp ? "win" : (nOwn < nComp ? "lose" : "tie"));
            cwMove.push(nOwn);
            lwMove.push(lwOwn);
            compCwMove.push(nComp);
            lwCompMove.push(lwComp);
            compScoresByProd.push(cScores);
            topCompName.push(prod.comps[bestCi]);
          });

          const provName = d.provinces[k % d.provinces.length] || d.province;
          const shopName = `${shopPrefixes[(globalIdx + dIdx) % shopPrefixes.length]} (${d.code}-${String(k + 1).padStart(2, "0")})`;
          const channel = channels[(globalIdx + k) % channels.length];
          const lwVisited = dashHash(seedBase * 3.1 + 17) < 0.845;

          outlets.push({
            id: "OUT-" + String(globalIdx).padStart(3, "0"),
            name: shopName, region: d.region, dealer: d.code, province: provName,
            district: matchedComm ? matchedComm.district : provName,
            commune: matchedComm ? matchedComm.commune : "Sangkat Kandal",
            village: VILLAGE_POOL[(globalIdx + k) % VILLAGE_POOL.length],
            channel, lat, lon, date: "Current Week",
            lwVisited, scores, cwMove, lwMove, compCwMove, lwCompMove, compScoresByProd, topCompName
          });
        }
      });

      window._cmfb500OutletsCacheV2 = outlets;
      return outlets;
    }

    function getOutletRiskSeverity(outlet) {
      const activeProds = getActiveProducts();
      let minOwn = 10;
      activeProds.forEach(p => {
        const val = outlet.cwMove[p.idx];
        if (val < minOwn) minOwn = val;
      });
      return classifySeverity(minOwn); // "EMERGENCY" (<5) | "CRITICAL" (5-7) | "NORMAL" (8-10)
    }

    function getDashOutletStatus(outlet) {
      const activeProds = getActiveProducts();
      if (activeProds.length === 1) return outlet.scores[activeProds[0].idx] || "tie";
      let w = 0, l = 0;
      activeProds.forEach(p => {
        const s = outlet.scores[p.idx];
        if (s === "win") w++;
        else if (s === "lose") l++;
      });
      return w > l ? "win" : (l > w ? "lose" : "tie");
    }

    function getDashFilteredOutlets(all) {
      return all.filter(o => {
        if (dashMapState.regions.size > 0 && !dashMapState.regions.has(o.region)) return false;
        if (dashMapState.dealers.size > 0 && !dashMapState.dealers.has(o.dealer)) return false;
        if (dashMapState.provinces.size > 0 && !dashMapState.provinces.has(o.province)) return false;
        return true;
      });
    }

    function autoFitDashMapToSelection() {
      const dealers = getKmlDealersList();
      const provinces = getKmlProvincesList();
      let boxes = [];
      if (dashMapState.dealers.size > 0) boxes = dealers.filter(d => dashMapState.dealers.has(d.code)).map(d => d.bbox);
      else if (dashMapState.provinces.size > 0) boxes = provinces.filter(p => dashMapState.provinces.has(p.name)).map(p => p.bbox);
      else if (dashMapState.regions.size > 0) boxes = dealers.filter(d => dashMapState.regions.has(d.region)).map(d => d.bbox);

      if (!boxes.length) {
        dashMapState.centerLat = 12.56; dashMapState.centerLon = 104.95; dashMapState.zoomLevel = 7.35;
        return;
      }
      let minLon = Infinity, minLat = Infinity, maxLon = -Infinity, maxLat = -Infinity;
      boxes.forEach(b => {
        minLon = Math.min(minLon, b[0]); minLat = Math.min(minLat, b[1]);
        maxLon = Math.max(maxLon, b[2]); maxLat = Math.max(maxLat, b[3]);
      });
      const W = 1320, H = 820;
      const spanX0 = Math.max(1e-5, Math.abs(lonToWorldX(maxLon, 0) - lonToWorldX(minLon, 0)));
      const spanY0 = Math.max(1e-5, Math.abs(latToWorldY(minLat, 0) - latToWorldY(maxLat, 0)));
      const zx = Math.log2((W * 0.72) / spanX0);
      const zy = Math.log2((H * 0.72) / spanY0);
      dashMapState.centerLon = (minLon + maxLon) / 2;
      dashMapState.centerLat = (minLat + maxLat) / 2;
      dashMapState.zoomLevel = Math.max(6.8, Math.min(13.5, Math.min(zx, zy)));
    }

    function dashMapZoom(deltaZ) {
      dashMapState.zoomLevel = Math.max(6.0, Math.min(16.0, dashMapState.zoomLevel + deltaZ));
      renderDashMap();
    }
    function dashMapReset() { autoFitDashMapToSelection(); renderDashMap(); }

    function initDashMapInteractions() {
      if (dashMapState.initialized) return;
      const canvas = document.getElementById("dash-map-canvas");
      if (!canvas) return;
      dashMapState.initialized = true;

      document.addEventListener("click", (e) => {
        if (!e.target.closest("[data-ms-root]")) closeAllMsPopovers();
      });

      canvas.addEventListener("wheel", (e) => {
        e.preventDefault();
        dashMapState.zoomLevel = Math.max(6.0, Math.min(16.0, dashMapState.zoomLevel + (e.deltaY < 0 ? 0.55 : -0.55)));
        renderDashMap();
      }, { passive: false });

      canvas.addEventListener("mousedown", (e) => {
        dashMapState.dragging = true; dashMapState.lastX = e.clientX; dashMapState.lastY = e.clientY;
      });
      window.addEventListener("mouseup", () => { dashMapState.dragging = false; });

      canvas.addEventListener("mousemove", (e) => {
        const rect = canvas.getBoundingClientRect();
        const cx = (e.clientX - rect.left) * (canvas.width / rect.width);
        const cy = (e.clientY - rect.top) * (canvas.height / rect.height);

        if (dashMapState.dragging) {
          const dx = (e.clientX - dashMapState.lastX) * (canvas.width / rect.width);
          const dy = (e.clientY - dashMapState.lastY) * (canvas.height / rect.height);
          const z = dashMapState.zoomLevel;
          dashMapState.centerLon = worldXToLon(lonToWorldX(dashMapState.centerLon, z) - dx, z);
          dashMapState.centerLat = worldYToLat(latToWorldY(dashMapState.centerLat, z) - dy, z);
          dashMapState.lastX = e.clientX; dashMapState.lastY = e.clientY;
          renderDashMap();
          return;
        }

        let hitStation = null;
        for (let i = dashMapState.renderedStations.length - 1; i >= 0; i--) {
          const st = dashMapState.renderedStations[i];
          if (Math.hypot(cx - st.x, cy - st.y) <= st.r + 4) { hitStation = st; break; }
        }
        if (hitStation) {
          canvas.style.cursor = "pointer";
          updateDashStationTooltip(hitStation, e.clientX - rect.left, e.clientY - rect.top, rect.width, rect.height);
          return;
        }

        let hit = null;
        for (let i = dashMapState.renderedPins.length - 1; i >= 0; i--) {
          const pin = dashMapState.renderedPins[i];
          if (Math.hypot(cx - pin.x, cy - pin.y) <= Math.max(12, pin.r + 6)) { hit = pin; break; }
        }
        const prevHover = dashMapState.hoveredId;
        dashMapState.hoveredId = hit ? hit.outlet.id : null;
        canvas.style.cursor = hit ? "pointer" : "grab";
        updateDashTooltip(hit, e.clientX - rect.left, e.clientY - rect.top, rect.width, rect.height);
        if (prevHover !== dashMapState.hoveredId) renderDashMap();
      });

      canvas.addEventListener("mouseleave", () => {
        dashMapState.hoveredId = null;
        const tip = document.getElementById("dash-map-tooltip");
        if (tip) tip.classList.add("hidden");
        renderDashMap();
      });

      canvas.addEventListener("click", (e) => {
        const rect = canvas.getBoundingClientRect();
        const cx = (e.clientX - rect.left) * (canvas.width / rect.width);
        const cy = (e.clientY - rect.top) * (canvas.height / rect.height);

        for (let i = dashMapState.renderedStations.length - 1; i >= 0; i--) {
          const st = dashMapState.renderedStations[i];
          if (Math.hypot(cx - st.x, cy - st.y) <= st.r + 4) {
            msToggleItem("dealer", st.dealer.code);
            return;
          }
        }
      });
    }

    function updateDashStationTooltip(st, mx, my, stageW, stageH) {
      const tip = document.getElementById("dash-map-tooltip");
      if (!tip) return;
      const d = st.dealer;
      tip.innerHTML = `
        <div class="flex items-center gap-2 mb-1.5">
          <img src="${CMFB_DEALER_LOGO_URI}" alt="CMFB" class="w-6 h-6 rounded-full bg-white p-0.5 object-contain shrink-0" />
          <div class="min-w-0">
            <div class="font-extrabold text-emerald-300 leading-tight">Dealer · ${d.region} / ${d.code}</div>
            <div class="text-[10px] text-slate-300 truncate">${d.provinces.join(", ")}</div>
          </div>
        </div>
        <div class="text-[10px] text-slate-400 font-mono">${d.stationLat.toFixed(5)}, ${d.stationLon.toFixed(5)}</div>
        <div class="text-[9px] text-emerald-300/90 mt-1">Click logo pin to view District &amp; Commune boundaries</div>`;
      tip.classList.remove("hidden");
      tip.style.left = Math.min(stageW - 265, Math.max(10, mx + 14)) + "px";
      tip.style.top = Math.min(stageH - 120, Math.max(10, my - 10)) + "px";
    }

    function updateDashTooltip(hit, mx, my, stageW, stageH) {
      const tip = document.getElementById("dash-map-tooltip");
      if (!tip) return;
      if (!hit) { tip.classList.add("hidden"); return; }
      const o = hit.outlet;
      const sev = hit.severity || getOutletRiskSeverity(o);
      const pill = sev === "EMERGENCY"
        ? "bg-red-500/25 text-red-200 border-red-400/50"
        : "bg-amber-500/25 text-amber-200 border-amber-400/50";
      const sevLabel = sev === "EMERGENCY" ? "EMERGENCY (<5)" : "CRITICAL (5–7)";
      const activeProds = getActiveProducts().slice(0, 4);
      const rows = activeProds.map(p => {
        const s = o.scores[p.idx];
        const c = s === "win" ? "text-emerald-300" : (s === "lose" ? "text-rose-300" : "text-amber-300");
        const [nOwn, nComp] = normalizeBase10Pair(o.cwMove[p.idx], o.compCwMove[p.idx]);
        const compNm = o.topCompName[p.idx] || p.comps[0];
        return `<div class="flex items-center justify-between gap-2 text-[10px]">
          <span class="text-slate-200 truncate">${p.cmfb} <span class="text-slate-400">vs ${compNm}</span></span>
          <span class="font-extrabold tabular-nums shrink-0 ${c}">${nOwn} : ${nComp}</span>
        </div>`;
      }).join("");
      tip.innerHTML = `
        <div class="flex items-center justify-between gap-2 mb-1">
          <span class="font-bold text-white truncate">${o.name}</span>
          <span class="px-1.5 py-0.5 rounded-full text-[9px] font-bold border ${pill}">${sevLabel}</span>
        </div>
        <div class="text-[10px] text-slate-300 space-y-0.5 mb-2 bg-white/5 rounded-lg p-1.5">
          <div><span class="text-slate-400">Province:</span> <strong>${o.province}</strong> · <span class="text-slate-400">District:</span> ${o.district}</div>
          <div><span class="text-slate-400">Commune:</span> ${o.commune} · <span class="text-slate-400">Village:</span> ${o.village}</div>
        </div>
        <div class="space-y-1 border-t border-white/10 pt-1.5">${rows}</div>`;
      tip.classList.remove("hidden");
      tip.style.left = Math.min(stageW - 295, Math.max(10, mx + 14)) + "px";
      tip.style.top = Math.min(stageH - 210, Math.max(10, my - 10)) + "px";
    }

    function computeProductStats(outlets, prod) {
      let w = 0, l = 0, t = 0, sumCw = 0, sumLw = 0, sumLwComp = 0, lwVisits = 0;
      const compSums = prod.comps.map(() => 0);
      const compWins = prod.comps.map(() => 0);

      outlets.forEach(o => {
        const s = o.scores[prod.idx];
        if (s === "win") w++;
        else if (s === "lose") l++;
        else t++;
        sumCw += o.cwMove[prod.idx];
        sumLw += o.lwMove[prod.idx];
        sumLwComp += (o.lwCompMove ? o.lwCompMove[prod.idx] : o.compCwMove[prod.idx]);
        if (o.lwVisited) lwVisits++;
        const cArr = o.compScoresByProd[prod.idx] || [o.compCwMove[prod.idx]];
        cArr.forEach((val, ci) => {
          compSums[ci] += val;
          if (val > o.cwMove[prod.idx]) compWins[ci]++;
        });
      });

      const n = outlets.length;
      let bestCi = 0;
      for (let ci = 1; ci < prod.comps.length; ci++) {
        if (compSums[ci] > compSums[bestCi] || (compSums[ci] === compSums[bestCi] && compWins[ci] > compWins[bestCi])) {
          bestCi = ci;
        }
      }
      const topComp = prod.comps[bestCi];
      const rawCw = n ? (sumCw / n) : prod.baseCw;
      const rawComp = n ? (compSums[bestCi] / n) : prod.baseComp;
      const rawLw = n ? (sumLw / n) : prod.baseLw;
      const rawLwComp = n ? (sumLwComp / n) : prod.baseComp;

      const [cwAvg, compAvg] = normalizeBase10Pair(rawCw, rawComp);
      const [lwAvg, lwCompAvg] = normalizeBase10Pair(rawLw, rawLwComp);
      const delta = cwAvg - lwAvg;

      const winPct = n ? Math.round((w / n) * 100) : 0;
      const tiePct = n ? Math.round((t / n) * 100) : 0;
      const losePct = n ? Math.max(0, 100 - winPct - tiePct) : 0;
      return { prod, topComp, w, l, t, n, lwVisits, cwVisits: n, visitDelta: n - lwVisits, cwAvg, compAvg, lwAvg, lwCompAvg, delta, winPct, tiePct, losePct };
    }

    // Build Commune & Village Risk Notes (Emergency <5 | Critical 5-7 | Normal 8-10)
    function buildCommuneRiskNotes(outlets, activeProds) {
      const byKey = new Map();
      outlets.forEach(o => {
        const key = `${o.commune}||${o.village}||${o.dealer}`;
        if (!byKey.has(key)) {
          byKey.set(key, {
            commune: o.commune, village: o.village, district: o.district,
            province: o.province, dealer: o.dealer, outlets: []
          });
        }
        byKey.get(key).outlets.push(o);
      });

      const notes = [];
      byKey.forEach(grp => {
        let minOwn = 10;
        const prodLines = [];
        activeProds.slice(0, 4).forEach(p => {
          let sOwn = 0, sComp = 0;
          grp.outlets.forEach(o => { sOwn += o.cwMove[p.idx]; sComp += o.compCwMove[p.idx]; });
          const [nOwn, nComp] = normalizeBase10Pair(sOwn / grp.outlets.length, sComp / grp.outlets.length);
          const compNm = grp.outlets[0].topCompName[p.idx] || p.comps[0];
          if (nOwn < minOwn) minOwn = nOwn;
          prodLines.push({ cmfb: p.cmfb, comp: compNm, own: nOwn, compScore: nComp });
        });
        const severity = classifySeverity(minOwn);
        notes.push({ ...grp, minOwn, severity, prodLines });
      });

      // Sort: Emergency first, then Critical, then Normal
      const rank = { EMERGENCY: 0, CRITICAL: 1, NORMAL: 2 };
      notes.sort((a, b) => rank[a.severity] - rank[b.severity] || a.minOwn - b.minOwn || a.commune.localeCompare(b.commune));
      return notes;
    }

    function initMapDashboardTab() { renderDashMapDashboard(); }

    function renderDashMapDashboard() {
      initDashMapInteractions();
      updateMsButtonLabels();

      const allOutlets = buildDashOutletsDataset();
      const filtered = getDashFilteredOutlets(allOutlets);
      const activeProds = getActiveProducts();
      const catProds = getCategoryProducts();

      let winC = 0, loseC = 0, tieC = 0, lwVisits = 0;
      filtered.forEach(o => {
        const st = getDashOutletStatus(o);
        if (st === "win") winC++;
        else if (st === "lose") loseC++;
        else tieC++;
        if (o.lwVisited) lwVisits++;
      });

      const total = filtered.length;
      const winPct = total ? Math.round((winC / total) * 100) : 0;
      const losePct = total ? Math.round((loseC / total) * 100) : 0;
      const tiePct = total ? Math.max(0, 100 - winPct - losePct) : 0;
      const visitDelta = total - lwVisits;
      const visitPct = lwVisits ? Math.round((visitDelta / lwVisits) * 100) : (total ? 100 : 0);

      const prodStats = activeProds.map(p => computeProductStats(filtered, p));
      const avgCwMove = prodStats.length ? Math.round(prodStats.reduce((a, s) => a + s.cwAvg, 0) / prodStats.length) : 0;
      const avgLwMove = prodStats.length ? Math.round(prodStats.reduce((a, s) => a + s.lwAvg, 0) / prodStats.length) : 0;
      const avgMoveDelta = avgCwMove - avgLwMove;

      const selectedOrder = [...dashMapState.products];
      const rotatedCatProds = [
        ...selectedOrder.map(k => catProds.find(p => String(p.idx) === String(k))).filter(Boolean),
        ...catProds.filter(p => !dashMapState.products.has(String(p.idx)))
      ];
      const catStats = rotatedCatProds.map(p => computeProductStats(filtered, p));
      const bestStat = [...prodStats].sort((a, b) => b.winPct - a.winPct || b.cwAvg - a.cwAvg)[0];

      const dealerCount = getKmlDealersList().filter(d =>
        (dashMapState.regions.size === 0 || dashMapState.regions.has(d.region)) &&
        (dashMapState.dealers.size === 0 || dashMapState.dealers.has(d.code)) &&
        (dashMapState.provinces.size === 0 || d.provinces.some(pn => dashMapState.provinces.has(pn)))
      ).length;
      const regBadge = document.getElementById("dash-map-region-badge");
      if (regBadge) regBadge.textContent = `${dealerCount} Dealers • ${total} Outlets • ${activeProds.length} SKU${activeProds.length === 1 ? "" : "s"}`;

      const ctxLine = document.getElementById("dash-active-context");
      if (ctxLine) {
        const locParts = [
          dashMapState.regions.size ? [...dashMapState.regions].join(", ") : "All Regions",
          dashMapState.dealers.size ? `Dealers: ${[...dashMapState.dealers].slice(0, 3).join(", ")}${dashMapState.dealers.size > 3 ? "…" : ""}` : null,
          dashMapState.provinces.size ? [...dashMapState.provinces].slice(0, 2).join(", ") + (dashMapState.provinces.size > 2 ? "…" : "") : null
        ].filter(Boolean).join(" › ");
        const prodPart = dashMapState.products.size
          ? activeProds.map(p => p.cmfb).slice(0, 3).join(", ") + (activeProds.length > 3 ? ` +${activeProds.length - 3}` : "")
          : (dashMapState.categories.size ? [...dashMapState.categories].join(" + ") : `All ${ALL_CMFB_PRODUCTS.length} Survey Products`);
        ctxLine.textContent = `Cambodia Live Movement Map • ${locParts} • ${prodPart} • Base-10 Flexible Competitor`;
      }

      const setTxt = (id, v) => { const el = document.getElementById(id); if (el) el.textContent = v; };
      const setW = (id, pct) => { const el = document.getElementById(id); if (el) el.style.width = `${Math.max(0, Math.min(100, pct))}%`; };

      setTxt("dash-kpi-total", total);
      setTxt("dash-kpi-lw-total", `LW: ${lwVisits}`);
      setTxt("dash-kpi-total-wow", `${visitDelta >= 0 ? "+" : ""}${visitDelta} vs LW`);
      setTxt("dash-kpi-cov-pct", `${visitPct >= 0 ? "+" : ""}${visitPct}% WoW`);
      setW("dash-kpi-total-bar", total ? 100 : 0);

      setTxt("dash-kpi-win", winC);
      setTxt("dash-kpi-win-pct", winPct + "%");
      setW("dash-kpi-win-bar", winPct);

      setTxt("dash-kpi-lose", loseC);
      setTxt("dash-kpi-lose-pct", losePct + "%");
      setW("dash-kpi-lose-bar", losePct);

      setTxt("dash-kpi-tie", tieC);
      setTxt("dash-kpi-tie-pct", tiePct + "%");
      setW("dash-kpi-tie-bar", tiePct);

      setTxt("dash-kpi-rate", winPct + "%");
      setTxt("dash-kpi-move-pill", `Avg ${avgCwMove}/10`);
      setTxt("dash-kpi-move-wow", avgMoveDelta > 0 ? `▲ +${avgMoveDelta} WoW` : (avgMoveDelta < 0 ? `▼ ${avgMoveDelta} WoW` : `0 WoW`));
      setW("dash-kpi-rate-bar", winPct);
      setTxt("dash-kpi-top-sku", bestStat && total ? `Top: ${bestStat.prod.cmfb} (${bestStat.winPct}%)` : "No outlets in filter");

      // Product Matchup Cards (Selected first!)
      const stripCount = document.getElementById("dash-strip-count");
      if (stripCount) stripCount.textContent = dashMapState.products.size ? `${dashMapState.products.size} Selected / ${catProds.length} SKUs` : `${catProds.length} SKUs`;

      const cardsHost = document.getElementById("dash-product-cards");
      if (cardsHost) {
        const allActive = dashMapState.products.size === 0;
        const portfolioLabel = dashMapState.categories.size === 0 ? `All ${ALL_CMFB_PRODUCTS.length} Products` : `${[...dashMapState.categories].join("+")} (${catProds.length})`;
        const allCard = `
          <button type="button" onclick="setDashProduct('all')"
            class="snap-start shrink-0 w-[186px] text-left rounded-2xl p-3 border transition-all duration-200 cursor-pointer ${allActive
              ? "bg-emerald-50/75 border-emerald-600 shadow-[0_6px_18px_-8px_rgba(0,104,55,0.35)]"
              : "bg-white border-slate-200/85 hover:border-emerald-300"}">
            <div class="flex items-center justify-between gap-1">
              <span class="text-[10px] font-extrabold uppercase tracking-wider text-emerald-700 truncate">${portfolioLabel}</span>
              <span class="text-[10px] font-extrabold text-slate-800 tabular-nums">${winPct}% W</span>
            </div>
            <div class="text-xs font-extrabold text-slate-900 mt-1">Portfolio Overview</div>
            <div class="text-[10px] text-slate-400 mt-0.5">Avg Move ${avgCwMove} / 10</div>
            <div class="mt-2 pt-2 border-t border-slate-200/60 flex items-center justify-between text-[10px] font-bold tabular-nums">
              <span class="text-emerald-600">W ${winC}</span>
              <span class="text-rose-600">L ${loseC}</span>
              <span class="text-amber-600">T ${tieC}</span>
            </div>
          </button>`;

        const skuCards = catStats.map(st => {
          const isSel = dashMapState.products.has(String(st.prod.idx));
          const deltaCls = st.delta > 0 ? "text-emerald-600" : (st.delta < 0 ? "text-rose-600" : "text-slate-400");
          const deltaTxt = st.delta > 0 ? `▲+${st.delta} WoW` : (st.delta < 0 ? `▼${st.delta} WoW` : `0 WoW`);
          return `
            <button type="button" onclick="setDashProduct('${st.prod.idx}')"
              class="snap-start shrink-0 w-[200px] text-left rounded-2xl p-3 border transition-all duration-200 cursor-pointer ${isSel
                ? "bg-emerald-50/85 border-emerald-600 ring-1 ring-emerald-500/30 shadow-[0_6px_18px_-8px_rgba(0,104,55,0.35)]"
                : "bg-white border-slate-200/85 hover:border-emerald-300"}">
              <div class="flex items-center justify-between gap-1">
                <span class="px-1.5 py-0.5 rounded-md bg-slate-50 border border-slate-200/70 inline-flex items-baseline">${formatStyledMovementPair(st.cwAvg, st.compAvg)}</span>
                <span class="text-[10px] font-bold tabular-nums ${deltaCls}">${deltaTxt}</span>
              </div>
              <div class="text-xs font-extrabold text-slate-900 mt-1.5 truncate">${st.prod.cmfb}</div>
              <div class="text-[10px] text-slate-500 truncate">vs <strong class="font-semibold text-slate-700">${st.topComp}</strong></div>
              <div class="mt-2 pt-2 border-t border-slate-100 flex items-center justify-between text-[10px] font-bold tabular-nums">
                <span class="text-emerald-600">W ${st.w}</span>
                <span class="text-rose-600">L ${st.l}</span>
                <span class="text-amber-600">T ${st.t}</span>
                <span class="text-slate-800">${st.winPct}%</span>
              </div>
            </button>`;
        }).join("");
        cardsHost.innerHTML = dashMapState.products.size > 0 ? (skuCards + allCard) : (allCard + skuCards);
      }

      // Win / Lose Share (%)
      const shareSub = document.getElementById("dash-share-subtitle");
      if (shareSub) shareSub.textContent = `${prodStats.length} SKU${prodStats.length === 1 ? "" : "s"} • ${total} Outlets`;
      const barsHost = document.getElementById("dash-product-bars");
      if (barsHost) {
        if (!total) {
          barsHost.innerHTML = `<div class="py-6 text-center text-xs text-slate-400">No outlets match current filters.</div>`;
        } else {
          barsHost.innerHTML = prodStats.map(st => `
            <div class="space-y-1 cursor-pointer group" onclick="setDashProduct('${st.prod.idx}')">
              <div class="flex items-center justify-between text-[11px]">
                <span class="font-bold text-slate-700 group-hover:text-emerald-700 transition-colors truncate pr-2">${st.prod.cmfb}</span>
                <span class="font-extrabold tabular-nums shrink-0 ${st.winPct >= 50 ? "text-emerald-600" : "text-rose-600"}">${st.winPct}% W</span>
              </div>
              <div class="h-2 w-full rounded-full overflow-hidden flex bg-slate-100">
                <div class="h-full bg-emerald-500 transition-all duration-500" style="width:${st.winPct}%"></div>
                <div class="h-full bg-amber-400 transition-all duration-500" style="width:${st.tiePct}%"></div>
                <div class="h-full bg-rose-500 transition-all duration-500" style="width:${st.losePct}%"></div>
              </div>
              <div class="flex items-center justify-between text-[9px] text-slate-400 tabular-nums">
                <span>vs ${st.topComp} (${st.cwAvg}:${st.compAvg})</span><span>W ${st.w} · L ${st.l}</span>
              </div>
            </div>`).join("");
        }
      }

      // Render Commune & Village Movement Risk Notes (Emergency <5 | Critical 5-7 | Normal 8-10)
      const allRiskNotes = buildCommuneRiskNotes(filtered, activeProds);
      const emCnt = allRiskNotes.filter(n => n.severity === "EMERGENCY").length;
      const crCnt = allRiskNotes.filter(n => n.severity === "CRITICAL").length;
      const noCnt = allRiskNotes.filter(n => n.severity === "NORMAL").length;
      setTxt("risk-cnt-emergency", emCnt);
      setTxt("risk-cnt-critical", crCnt);
      setTxt("risk-cnt-normal", noCnt);

      const visibleRiskNotes = dashMapState.riskFilter === "ALL"
        ? allRiskNotes
        : allRiskNotes.filter(n => n.severity === dashMapState.riskFilter);

      const riskHost = document.getElementById("dash-risk-notes-grid");
      if (riskHost) {
        if (!visibleRiskNotes.length) {
          riskHost.innerHTML = `<div class="col-span-full py-6 text-center text-xs text-slate-400">No communes/villages match this severity level.</div>`;
        } else {
          riskHost.innerHTML = visibleRiskNotes.slice(0, 36).map(n => {
            const sevStyle = n.severity === "EMERGENCY"
              ? { border: "border-red-200 bg-red-50/40", badge: "bg-red-600 text-white", label: "EMERGENCY (<5)" }
              : (n.severity === "CRITICAL"
                ? { border: "border-amber-200 bg-amber-50/40", badge: "bg-amber-500 text-white", label: "CRITICAL (5–7)" }
                : { border: "border-emerald-200 bg-white", badge: "bg-[#008445] text-white", label: "NORMAL (8–10)" });
            const pRows = n.prodLines.map(pl => `
              <div class="flex items-center justify-between gap-2 text-[10px] pt-1 border-t border-slate-200/60">
                <span class="font-bold text-slate-700 truncate">${pl.cmfb} <span class="font-normal text-slate-400">vs ${pl.comp}</span></span>
                <span class="shrink-0 inline-flex items-baseline">${formatStyledMovementPair(pl.own, pl.compScore)}</span>
              </div>`).join("");
            return `
              <div class="rounded-xl p-3 border ${sevStyle.border} shadow-2xs space-y-1.5">
                <div class="flex items-start justify-between gap-2">
                  <div class="min-w-0">
                    <div class="text-xs font-extrabold text-slate-900 truncate">${n.commune} · ${n.village}</div>
                    <div class="text-[10px] text-slate-500 truncate">${n.district} • ${n.province} (${n.dealer})</div>
                  </div>
                  <span class="px-2 py-0.5 rounded-full text-[9px] font-extrabold shrink-0 ${sevStyle.badge}">${sevStyle.label}</span>
                </div>
                <div class="space-y-1 pt-0.5">${pRows}</div>
              </div>`;
          }).join("");
        }
      }

      // Render History Movement Rate — Last Week vs Current Week (EXACT 6 COLUMNS)
      const visitBadge = document.getElementById("dash-visit-wow-badge");
      if (visitBadge) visitBadge.textContent = `Visits: LW ${lwVisits} → CW ${total} (${visitDelta >= 0 ? "+" : ""}${visitDelta})`;
      const histBadge = document.getElementById("dash-hist-move-badge");
      if (histBadge) histBadge.textContent = `Avg ${avgLwMove} → ${avgCwMove} (${avgMoveDelta > 0 ? "+" : ""}${avgMoveDelta})`;

      const histTbody = document.getElementById("dash-history-movement-tbody");
      if (histTbody) {
        if (!total) {
          histTbody.innerHTML = `<tr><td colspan="6" class="py-8 text-center text-slate-400 text-xs">No outlets match the selected filters.</td></tr>`;
        } else {
          histTbody.innerHTML = prodStats.map(st => {
            const isSel = dashMapState.products.has(String(st.prod.idx));
            const catDot = st.prod.cat === "BEER" ? "bg-amber-400" : (st.prod.cat === "WATER" ? "bg-sky-400" : "bg-emerald-500");
            return `
              <tr onclick="setDashProduct('${st.prod.idx}')"
                class="cursor-pointer transition-colors ${isSel ? "bg-emerald-50/70" : "hover:bg-slate-50/90"}">
                <td class="py-2.5 pl-4 pr-2">
                  <div class="flex items-center gap-2">
                    <span class="w-1.5 h-1.5 rounded-full shrink-0 ${catDot}"></span>
                    <div>
                      <div class="font-bold text-slate-900">${st.prod.cmfb}</div>
                      <div class="text-[9px] font-semibold text-slate-400">${st.prod.cat}</div>
                    </div>
                  </div>
                </td>
                <td class="py-2.5 px-2 text-center">${formatStyledMovementPair(st.lwAvg, st.lwCompAvg)}</td>
                <td class="py-2.5 px-2 text-center">${formatStyledMovementPair(st.cwAvg, st.compAvg)}</td>
                <td class="py-2.5 px-2 font-semibold text-slate-700">${st.topComp}</td>
                <td class="py-2.5 px-2 text-center font-semibold text-slate-500 tabular-nums">${st.lwVisits}</td>
                <td class="py-2.5 pl-2 pr-4 text-center font-extrabold text-slate-900 tabular-nums">${st.cwVisits}</td>
              </tr>`;
          }).join("");
        }
      }

      window._dashLatestSnapshot = { filtered, activeProds, prodStats, catStats, allRiskNotes, visibleRiskNotes, winC, loseC, tieC, total, lwVisits, visitDelta, avgCwMove, avgLwMove };
      renderDashMap();
    }

    function renderDashMapToContext(ctx, W, H, forceOfflineVector = false) {
      const showDealers = document.getElementById("dash-opt-dealers")?.checked ?? true;
      const layer = dashMapState.mapLayer;
      const isSat = layer === "satellite";
      const isStreet = layer === "street";
      const isAreas = layer === "areas";

      const allOutlets = buildDashOutletsDataset();
      const filtered = getDashFilteredOutlets(allOutlets);

      const z = dashMapState.zoomLevel;
      const centerWX = lonToWorldX(dashMapState.centerLon, z);
      const centerWY = latToWorldY(dashMapState.centerLat, z);
      const proj = (lon, lat) => [
        W / 2 + (lonToWorldX(lon, z) - centerWX),
        H / 2 + (latToWorldY(lat, z) - centerWY)
      ];

      ctx.fillStyle = isSat ? "#132a38" : (isStreet ? "#d8ecfa" : "#d9e7ef");
      ctx.fillRect(0, 0, W, H);

      let tilesDrawn = 0;
      if (!forceOfflineVector && (isSat || isStreet)) {
        const tz = Math.max(5, Math.min(16, Math.round(z)));
        const scale = Math.pow(2, z - tz);
        const tileSize = 256 * scale;
        const maxTile = Math.pow(2, tz);
        const topLeftWX = centerWX - W / 2, topLeftWY = centerWY - H / 2;
        const xStart = Math.floor(topLeftWX / tileSize), xEnd = Math.floor((topLeftWX + W) / tileSize);
        const yStart = Math.floor(topLeftWY / tileSize), yEnd = Math.floor((topLeftWY + H) / tileSize);

        for (let tx = xStart; tx <= xEnd; tx++) {
          for (let ty = yStart; ty <= yEnd; ty++) {
            if (ty < 0 || ty >= maxTile) continue;
            const wrapX = ((tx % maxTile) + maxTile) % maxTile;
            const entry = requestSlippyTile(layer, tz, wrapX, ty);
            if (entry.status === "ok") {
              ctx.drawImage(entry.img, Math.floor(tx * tileSize - topLeftWX), Math.floor(ty * tileSize - topLeftWY), Math.ceil(tileSize) + 1, Math.ceil(tileSize) + 1);
              tilesDrawn++;
            }
          }
        }
      }

      const traceRings = (rings) => {
        ctx.beginPath();
        rings.forEach(ring => {
          ring.forEach((pt, idx) => {
            const [x, y] = proj(pt[0], pt[1]);
            if (idx === 0) ctx.moveTo(x, y); else ctx.lineTo(x, y);
          });
          ctx.closePath();
        });
      };

      const dealers = getKmlDealersList();
      const provinces = getKmlProvincesList();

      dealers.forEach((d, idx) => {
        const isRegionMatch = dashMapState.regions.size === 0 || dashMapState.regions.has(d.region);
        const isDealerMatch = dashMapState.dealers.size === 0 || dashMapState.dealers.has(d.code);
        const isProvMatch = dashMapState.provinces.size === 0 || d.provinces.some(pn => dashMapState.provinces.has(pn));
        const isActive = isRegionMatch && isDealerMatch && isProvMatch;
        const isSelDealer = dashMapState.dealers.has(d.code);

        if (isAreas) {
          traceRings(d.rings);
          ctx.fillStyle = isSelDealer ? "#c4e4d3" : (isActive ? AREA_FILLS[idx % AREA_FILLS.length] : "#edf2f4");
          ctx.fill();
          ctx.strokeStyle = isSelDealer ? "#006837" : "#ffffff";
          ctx.lineWidth = isSelDealer ? 2.2 : 1.1;
          ctx.stroke();
        } else if (tilesDrawn === 0) {
          traceRings(d.rings);
          ctx.fillStyle = isSat ? (isActive ? "#2a452e" : "#1d3024") : (isActive ? "#f6f8f5" : "#eaeff3");
          ctx.fill();
          ctx.strokeStyle = isSat ? "rgba(255,255,255,0.22)" : "#cbd5e1";
          ctx.lineWidth = 0.85;
          ctx.stroke();
        } else if (isSelDealer) {
          traceRings(d.rings);
          ctx.fillStyle = "rgba(16, 185, 129, 0.14)";
          ctx.fill();
          ctx.strokeStyle = "#34d399";
          ctx.lineWidth = 2.4;
          ctx.stroke();
        }
      });

      // Draw REAL District & Commune Boundary Lines + Commune Labels inside Selected Dealer(s)!
      if (dashMapState.dealers.size > 0) {
        dashMapState.dealers.forEach(dCode => {
          const comms = getDealerCommunes(dCode);
          comms.forEach(c => {
            ctx.beginPath();
            c.ring.forEach((pt, idx) => {
              const [x, y] = proj(pt[0], pt[1]);
              if (idx === 0) ctx.moveTo(x, y); else ctx.lineTo(x, y);
            });
            ctx.closePath();
            ctx.save();
            ctx.setLineDash([4, 3]);
            ctx.strokeStyle = isSat ? "rgba(254, 240, 138, 0.68)" : "rgba(15, 23, 42, 0.42)";
            ctx.lineWidth = 1.05;
            ctx.stroke();
            ctx.restore();

            // Subtle Commune label inside each commune boundary
            if (z >= 9.0) {
              const [lx, ly] = proj(c.label[0], c.label[1]);
              if (lx > 10 && lx < W - 10 && ly > 10 && ly < H - 10) {
                ctx.fillStyle = isSat ? "rgba(255, 255, 255, 0.88)" : "#334155";
                ctx.font = "700 9px Inter, system-ui, sans-serif";
                ctx.textAlign = "center";
                ctx.fillText(c.commune, lx, ly);
              }
            }
          });
        });
      }

      provinces.forEach(p => {
        const isSelProv = dashMapState.provinces.has(p.name);
        if (!isAreas && !isSelProv && tilesDrawn > 0) {
          traceRings(p.rings);
          ctx.strokeStyle = isSat ? "rgba(255, 255, 255, 0.28)" : "rgba(15, 23, 42, 0.18)";
          ctx.lineWidth = 1.0;
          ctx.stroke();
          return;
        }
        traceRings(p.rings);
        if (isSelProv) {
          ctx.fillStyle = isSat ? "rgba(52, 211, 153, 0.16)" : "rgba(0, 104, 55, 0.10)";
          ctx.fill();
        }
        ctx.strokeStyle = isSelProv ? (isSat ? "#34d399" : "#006837") : (isAreas ? "#ffffff" : "rgba(255,255,255,0.45)");
        ctx.lineWidth = isSelProv ? 2.4 : 1.35;
        ctx.stroke();
      });

      if (isAreas || tilesDrawn === 0) {
        provinces.forEach(p => {
          const [lx, ly] = proj(p.label[0], p.label[1]);
          if (lx < -60 || lx > W + 60 || ly < -30 || ly > H + 30) return;
          const isSel = dashMapState.provinces.has(p.name);
          ctx.fillStyle = isSat ? (isSel ? "#6ee7b7" : "rgba(255,255,255,0.78)") : (isSel ? "#006837" : "#475569");
          ctx.font = `${isSel ? "800" : "700"} 10px Inter, system-ui, sans-serif`;
          ctx.textAlign = "center";
          ctx.fillText(p.name.toUpperCase(), lx, ly);
        });
      }

      // Map Points: Show ONLY 2 Alert Tiers (<5 Emergency = Red, 5-7 Critical = Amber; Normal 8-10 hidden)
      const pins = [];
      const alertOutlets = filtered.filter(o => {
        const sev = getOutletRiskSeverity(o);
        return sev === "EMERGENCY" || sev === "CRITICAL";
      });
      const basePinR = alertOutlets.length > 220 ? 4.8 : (alertOutlets.length > 80 ? 6.0 : 7.4);
      alertOutlets.forEach(o => {
        const [x, y] = proj(o.lon, o.lat);
        if (x < -20 || x > W + 20 || y < -20 || y > H + 20) return;
        const sev = getOutletRiskSeverity(o);
        const st = getDashOutletStatus(o);
        const isHov = o.id === dashMapState.hoveredId;
        const rad = isHov ? Math.max(9.5, basePinR + 3.5) : basePinR;

        const fillCol = sev === "EMERGENCY" ? "#dc2626" : "#f59e0b";
        const ringCol = sev === "EMERGENCY" ? "rgba(220, 38, 38, 0.34)" : "rgba(245, 158, 11, 0.34)";

        if (isHov || alertOutlets.length <= 140) {
          ctx.beginPath();
          ctx.arc(x, y, rad + (isHov ? 5.5 : 2.6), 0, Math.PI * 2);
          ctx.fillStyle = ringCol;
          ctx.fill();
        }
        ctx.save();
        ctx.shadowColor = "rgba(0, 0, 0, 0.40)";
        ctx.shadowBlur = isHov ? 9 : 3.5;
        ctx.shadowOffsetY = 1.2;
        ctx.beginPath();
        ctx.arc(x, y, rad, 0, Math.PI * 2);
        ctx.fillStyle = fillCol;
        ctx.fill();
        ctx.restore();
        ctx.lineWidth = isHov ? 2.4 : 1.5;
        ctx.strokeStyle = "#ffffff";
        ctx.stroke();

        pins.push({ x, y, r: rad, outlet: o, status: st, severity: sev });
      });

      // Chip Mong FoodBev Logo Pins for Dealer Locations
      const stations = [];
      if (showDealers) {
        const logoReady = _dealerLogoImg.complete && _dealerLogoImg.naturalWidth > 0;
        dealers.forEach(d => {
          const isMatch = (dashMapState.regions.size === 0 || dashMapState.regions.has(d.region))
            && (dashMapState.dealers.size === 0 || dashMapState.dealers.has(d.code))
            && (dashMapState.provinces.size === 0 || d.provinces.some(pn => dashMapState.provinces.has(pn)));
          if (!isMatch) return;
          const [sx, sy] = proj(d.stationLon, d.stationLat);
          if (sx < -30 || sx > W + 30 || sy < -30 || sy > H + 30) return;

          const isSel = dashMapState.dealers.has(d.code);
          const r = isSel ? 16 : (z >= 9 ? 14.5 : 12.5);

          ctx.save();
          ctx.shadowColor = "rgba(15, 23, 42, 0.35)";
          ctx.shadowBlur = 7;
          ctx.shadowOffsetY = 2;
          ctx.beginPath();
          ctx.arc(sx, sy, r, 0, Math.PI * 2);
          ctx.fillStyle = "#ffffff";
          ctx.fill();
          ctx.restore();
          ctx.lineWidth = isSel ? 2.4 : 1.6;
          ctx.strokeStyle = isSel ? "#006837" : "rgba(0, 104, 55, 0.55)";
          ctx.stroke();

          if (logoReady) {
            ctx.save();
            ctx.beginPath();
            ctx.arc(sx, sy, r - 2, 0, Math.PI * 2);
            ctx.clip();
            const pad = r - 2.5;
            ctx.drawImage(_dealerLogoImg, sx - pad, sy - pad, pad * 2, pad * 2);
            ctx.restore();
          }

          if (z >= 8.2 || isSel || dashMapState.regions.size > 0 || dashMapState.dealers.size > 0) {
            ctx.font = "800 9px Inter, system-ui, sans-serif";
            const tw = ctx.measureText(d.code).width + 8;
            const bx = sx - tw / 2, by = sy + r + 2.5;
            ctx.fillStyle = isSel ? "#006837" : "rgba(15, 23, 42, 0.82)";
            ctx.beginPath();
            ctx.roundRect(bx, by, tw, 13, 4);
            ctx.fill();
            ctx.fillStyle = "#ffffff";
            ctx.textAlign = "center";
            ctx.fillText(d.code, sx, by + 9.5);
          }

          stations.push({ x: sx, y: sy, r, dealer: d });
        });
      }

      if (!forceOfflineVector) {
        dashMapState.renderedPins = pins;
        dashMapState.renderedStations = stations;
      }
    }

    function renderDashMap() {
      const canvas = document.getElementById("dash-map-canvas");
      if (!canvas) return;
      renderDashMapToContext(canvas.getContext("2d"), canvas.width, canvas.height, false);
    }

    // Draw styled Base-10 movement pair on export canvas (small Red vs Big #008445)
    function drawStyledPairCanvas(ctx, cx, cy, ownScore, compScore) {
      ctx.textAlign = "center";
      ctx.fillStyle = "#94a3b8";
      ctx.font = "700 12px Inter, system-ui, sans-serif";
      ctx.fillText(":", cx, cy);

      // Own (left)
      ctx.textAlign = "right";
      if (ownScore < compScore) {
        ctx.fillStyle = "#dc2626";
        ctx.font = "700 11px Inter, system-ui, sans-serif";
      } else {
        ctx.fillStyle = "#008445";
        ctx.font = "900 15px Inter, system-ui, sans-serif";
      }
      ctx.fillText(String(ownScore), cx - 7, cy);

      // Comp (right)
      ctx.textAlign = "left";
      if (compScore < ownScore) {
        ctx.fillStyle = "#dc2626";
        ctx.font = "700 11px Inter, system-ui, sans-serif";
      } else {
        ctx.fillStyle = "#008445";
        ctx.font = "900 15px Inter, system-ui, sans-serif";
      }
      ctx.fillText(String(compScore), cx + 7, cy);
    }

    // Executive Full-Report PNG Export: Selected Cards + Clean Map + Commune/Village Risk Notes + Exact 6-Col History Table
    function downloadDashboardMapPNG() {
      const snap = window._dashLatestSnapshot;
      if (!snap) return;
      const cards = snap.prodStats.slice(0, 6);
      const riskItems = (snap.visibleRiskNotes || []).slice(0, 6);
      const rows = snap.prodStats.slice(0, 12);

      const W = 1440;
      const headerH = 84;
      const cardsH = 114;
      const mapH = 580;
      const riskRows = Math.ceil(riskItems.length / 3);
      const riskH = riskItems.length ? (50 + riskRows * 92) : 0;
      const tableH = 74 + rows.length * 32;
      const H = headerH + cardsH + mapH + riskH + tableH + 72;

      const out = document.createElement("canvas");
      out.width = W; out.height = H;
      const ctx = out.getContext("2d");

      ctx.fillStyle = "#f8fafc";
      ctx.fillRect(0, 0, W, H);

      // 1. Header Banner
      ctx.fillStyle = "#006837";
      ctx.fillRect(0, 0, W, headerH);
      ctx.fillStyle = "#ffffff";
      ctx.font = "800 22px Inter, system-ui, sans-serif";
      ctx.textAlign = "left";
      ctx.fillText("CMFB Executive Movement Map & Weekly Report", 32, 38);
      ctx.fillStyle = "rgba(255,255,255,0.85)";
      ctx.font = "600 13px Inter, system-ui, sans-serif";
      ctx.fillText(document.getElementById("dash-active-context")?.textContent || "Cambodia Live Movement Intelligence", 32, 62);
      ctx.textAlign = "right";
      ctx.font = "700 13px Inter, system-ui, sans-serif";
      ctx.fillText(`Visits: LW ${snap.lwVisits} → CW ${snap.total} (${snap.visitDelta >= 0 ? "+" : ""}${snap.visitDelta})  |  Win ${snap.winC} · Lose ${snap.loseC} · Tie ${snap.tieC}`, W - 32, 48);

      // 2. Selected Product Matchup Cards
      const cardTop = headerH + 16;
      const cardGap = 12;
      const cardW = Math.floor((W - 64 - cardGap * (Math.max(1, cards.length) - 1)) / Math.max(1, cards.length));
      cards.forEach((st, i) => {
        const cx = 32 + i * (cardW + cardGap);
        ctx.fillStyle = "#ffffff"; ctx.strokeStyle = "#cbd5e1"; ctx.lineWidth = 1.2;
        ctx.beginPath(); ctx.roundRect(cx, cardTop, cardW, 92, 14); ctx.fill(); ctx.stroke();

        drawStyledPairCanvas(ctx, cx + 38, cardTop + 24, st.cwAvg, st.compAvg);
        ctx.textAlign = "right";
        ctx.fillStyle = st.delta > 0 ? "#059669" : (st.delta < 0 ? "#dc2626" : "#64748b");
        ctx.font = "700 11px Inter, system-ui, sans-serif";
        ctx.fillText(`${st.delta > 0 ? "▲+" : (st.delta < 0 ? "▼" : "")}${st.delta} WoW`, cx + cardW - 12, cardTop + 22);

        ctx.textAlign = "left";
        ctx.fillStyle = "#0f172a"; ctx.font = "800 13px Inter, system-ui, sans-serif";
        ctx.fillText(st.prod.cmfb.slice(0, 20), cx + 12, cardTop + 48);
        ctx.fillStyle = "#64748b"; ctx.font = "600 11px Inter, system-ui, sans-serif";
        ctx.fillText(`vs ${st.topComp}`.slice(0, 24), cx + 12, cardTop + 64);

        ctx.fillStyle = "#059669"; ctx.font = "700 11px Inter, system-ui, sans-serif";
        ctx.fillText(`W ${st.w} · L ${st.l} · T ${st.t}`, cx + 12, cardTop + 82);
        ctx.textAlign = "right"; ctx.fillStyle = "#0f172a"; ctx.font = "800 12px Inter, system-ui, sans-serif";
        ctx.fillText(`${st.winPct}%`, cx + cardW - 12, cardTop + 82);
      });

      // 3. Clean Map Frame (NO floating white box over map!)
      const mapTop = cardTop + 106;
      const mapCanvas = document.createElement("canvas");
      mapCanvas.width = W - 64; mapCanvas.height = mapH;
      const mCtx = mapCanvas.getContext("2d");
      renderDashMapToContext(mCtx, mapCanvas.width, mapCanvas.height, false);
      try {
        ctx.drawImage(mapCanvas, 32, mapTop);
        out.toDataURL("image/png");
      } catch (e) {
        renderDashMapToContext(mCtx, mapCanvas.width, mapCanvas.height, true);
        ctx.drawImage(mapCanvas, 32, mapTop);
      }
      ctx.strokeStyle = "#cbd5e1"; ctx.lineWidth = 1.5;
      ctx.strokeRect(32, mapTop, W - 64, mapH);

      // 4. Commune & Village Movement Risk Notes (Emergency <5 | Critical 5-7 | Normal 8-10)
      let curY = mapTop + mapH + 18;
      if (riskItems.length) {
        ctx.fillStyle = "#ffffff"; ctx.strokeStyle = "#cbd5e1";
        ctx.beginPath(); ctx.roundRect(32, curY, W - 64, riskH, 14); ctx.fill(); ctx.stroke();
        ctx.fillStyle = "#0f172a"; ctx.font = "800 14px Inter, system-ui, sans-serif"; ctx.textAlign = "left";
        ctx.fillText("Commune & Village Movement Risk Notes  (Emergency <5  •  Critical 5–7  •  Normal 8–10)", 48, curY + 26);

        const rw = Math.floor((W - 96 - 24) / 3);
        riskItems.forEach((n, i) => {
          const col = i % 3, row = Math.floor(i / 3);
          const rx = 48 + col * (rw + 12), ry = curY + 40 + row * 90;
          const bCol = n.severity === "EMERGENCY" ? "#dc2626" : (n.severity === "CRITICAL" ? "#d97706" : "#008445");
          ctx.fillStyle = n.severity === "EMERGENCY" ? "#fef2f2" : (n.severity === "CRITICAL" ? "#fffbeb" : "#f8fafc");
          ctx.strokeStyle = bCol; ctx.lineWidth = 1.2;
          ctx.beginPath(); ctx.roundRect(rx, ry, rw, 80, 10); ctx.fill(); ctx.stroke();

          ctx.fillStyle = "#0f172a"; ctx.font = "800 11px Inter, system-ui, sans-serif"; ctx.textAlign = "left";
          ctx.fillText(`${n.commune} · ${n.village}`.slice(0, 34), rx + 10, ry + 18);
          ctx.fillStyle = bCol; ctx.font = "800 9px Inter, system-ui, sans-serif"; ctx.textAlign = "right";
          ctx.fillText(n.severity, rx + rw - 10, ry + 18);

          n.prodLines.slice(0, 2).forEach((pl, pi) => {
            const py = ry + 40 + pi * 20;
            ctx.fillStyle = "#334155"; ctx.font = "600 10px Inter, system-ui, sans-serif"; ctx.textAlign = "left";
            ctx.fillText(`${pl.cmfb} vs ${pl.comp}`.slice(0, 34), rx + 10, py);
            drawStyledPairCanvas(ctx, rx + rw - 32, py, pl.own, pl.compScore);
          });
        });
        curY += riskH + 16;
      }

      // 5. History Movement Rate — Last Week vs Current Week (Exact 6 Columns)
      const tblTop = curY;
      ctx.fillStyle = "#ffffff"; ctx.strokeStyle = "#cbd5e1";
      ctx.beginPath(); ctx.roundRect(32, tblTop, W - 64, tableH, 14); ctx.fill(); ctx.stroke();

      ctx.fillStyle = "#0f172a"; ctx.font = "800 15px Inter, system-ui, sans-serif"; ctx.textAlign = "left";
      ctx.fillText("History Movement Rate — Last Week vs Current Week", 48, tblTop + 28);

      const cols = [48, 360, 580, 760, 1080, 1290];
      const hdrs = ["Own Product", "Last Movement", "Current Movement", "Competitor", "Last Week Outlet Visit", "Current Week Outlet Visit"];
      ctx.fillStyle = "#f1f5f9";
      ctx.fillRect(33, tblTop + 38, W - 66, 28);
      ctx.fillStyle = "#64748b"; ctx.font = "800 11px Inter, system-ui, sans-serif";
      hdrs.forEach((h, i) => {
        ctx.textAlign = (i === 0 || i === 3) ? "left" : "center";
        ctx.fillText(h, cols[i], tblTop + 56);
      });

      rows.forEach((st, idx) => {
        const ry = tblTop + 88 + idx * 32;
        if (idx % 2 === 1) { ctx.fillStyle = "#f8fafc"; ctx.fillRect(33, ry - 18, W - 66, 30); }
        ctx.textAlign = "left";
        ctx.fillStyle = "#0f172a"; ctx.font = "700 12px Inter, system-ui, sans-serif";
        ctx.fillText(st.prod.cmfb, cols[0], ry);

        drawStyledPairCanvas(ctx, cols[1], ry, st.lwAvg, st.lwCompAvg);
        drawStyledPairCanvas(ctx, cols[2], ry, st.cwAvg, st.compAvg);

        ctx.textAlign = "left";
        ctx.fillStyle = "#334155"; ctx.font = "600 12px Inter, system-ui, sans-serif";
        ctx.fillText(st.topComp, cols[3], ry);

        ctx.textAlign = "center";
        ctx.fillStyle = "#64748b"; ctx.font = "600 12px Inter, system-ui, sans-serif";
        ctx.fillText(String(st.lwVisits), cols[4], ry);
        ctx.fillStyle = "#0f172a"; ctx.font = "800 12px Inter, system-ui, sans-serif";
        ctx.fillText(String(st.cwVisits), cols[5], ry);
      });

      out.toBlob((blob) => {
        if (!blob) return;
        const a = document.createElement("a");
        a.href = URL.createObjectURL(blob);
        a.download = `CMFB_Executive_Movement_Report.png`;
        document.body.appendChild(a);
        a.click();
        setTimeout(() => { URL.revokeObjectURL(a.href); a.remove(); }, 1000);
        if (typeof showToast === "function") showToast("Exported Executive Map + Risk Notes + History PNG!", "success");
      }, "image/png");
    }"""


ADMIN_ACCESS_JS = """
    // ==================== ADMIN ROLE-BASED ACCESS (Telegram ID: 5400514256) ====================
    const ADMIN_TELEGRAM_IDS = new Set([5400514256]);
    let _previewAsAdmin = true;

    function isCurrentUserAdmin() {
      const tgUser = window.Telegram && window.Telegram.WebApp && window.Telegram.WebApp.initDataUnsafe && window.Telegram.WebApp.initDataUnsafe.user;
      if (tgUser && tgUser.id) {
        return ADMIN_TELEGRAM_IDS.has(Number(tgUser.id));
      }
      const qAdmin = new URLSearchParams(window.location.search).get("role");
      if (qAdmin === "user") return false;
      return _previewAsAdmin;
    }

    function togglePreviewRole() {
      _previewAsAdmin = !_previewAsAdmin;
      applyRoleAccessUI();
      if (!_previewAsAdmin && (activeTab === "report" || activeTab === "map")) {
        switchTab("new");
      }
    }

    function applyRoleAccessUI() {
      const isAdmin = isCurrentUserAdmin();
      const tRep = document.getElementById("tab-report");
      const tMap = document.getElementById("tab-map");
      if (tRep) tRep.classList.toggle("hidden", !isAdmin);
      if (tMap) tMap.classList.toggle("hidden", !isAdmin);

      // Update header role badge for preview testing outside Telegram
      const roleBtn = document.getElementById("tma-role-toggle");
      const tgUser = window.Telegram && window.Telegram.WebApp && window.Telegram.WebApp.initDataUnsafe && window.Telegram.WebApp.initDataUnsafe.user;
      if (roleBtn) {
        if (tgUser && tgUser.id) {
          roleBtn.classList.add("hidden");
        } else {
          roleBtn.classList.remove("hidden");
          roleBtn.textContent = isAdmin ? "🛡️ Admin (5400514256)" : "👤 User View (2 Tabs)";
        }
      }
    }
"""


def replace_block(text: str, start_marker: str, end_marker: str, replacement: str, include_end: bool = True) -> str:
    s = text.index(start_marker)
    e = text.index(end_marker, s) + (len(end_marker) if include_end else 0)
    return text[:s] + replacement + text[e:]


def strip_horeca_and_clean(html: str, is_standalone_dashboard: bool = False) -> str:
    if not is_standalone_dashboard:
        html = html.replace("GT &amp; HORECA Field Survey Tool", "General Trade (GT) Field Survey Tool")
        html = html.replace(
            "ប្រសិនបើ Report របស់បងៗជាប្រភេទ HORECA សូមជ្រើសរើស HORECA។ បើ Report របស់បងៗជាប្រភេទ GT សូមជ្រើសរើស GT។",
            "ប្រភេទរបាយការណ៍ General Trade (GT)។",
        )
        html = html.replace(
            '<div class="grid grid-cols-2 gap-2.5">\n              <button type="button" id="btn-rt-gt"',
            '<div class="grid grid-cols-1 gap-2.5">\n              <button type="button" id="btn-rt-gt"',
        )
        html = re.sub(r'\s*<button type="button" id="btn-rt-horeca"[\s\S]*?</button>', "", html)
        html = html.replace(
            'Select <strong style="color: var(--tma-text);">GT</strong> or <strong style="color: var(--tma-text);">HORECA</strong> in',
            'Select <strong style="color: var(--tma-text);">GT</strong> in',
        )
        html = html.replace("[btnGt, btnHo].forEach(b => {", "[btnGt, btnHo].filter(Boolean).forEach(b => {")
        html = html.replace(
            'const activeBtn = rt === "gt" ? btnGt : btnHo;\n      activeBtn.style.backgroundColor',
            "const activeBtn = btnGt;\n      if (activeBtn) activeBtn.style.backgroundColor",
        )
        html = html.replace(
            'activeBtn.style.borderColor = "var(--tma-accent)";\n      activeBtn.style.color = "var(--tma-accent)";',
            'if (activeBtn) { activeBtn.style.borderColor = "var(--tma-accent)"; activeBtn.style.color = "var(--tma-accent)"; }',
        )
        html = html.replace("Report Type (GT or HORECA) is required.", "Report Type (GT) is required.")
        html = html.replace('["btn-rt-gt", "btn-rt-horeca"].forEach(id => {', '["btn-rt-gt"].forEach(id => {')
        html = re.sub(r'[ \t]*\{[^\n]*scope:\s*"HORECA"[^\n]*\},?\r?\n', "", html)
        html = html.replace(
            '<div id="preselect-prompt" class="tma-card rounded-2xl p-5 text-center text-xs"',
            '<div id="preselect-prompt" class="hidden tma-card rounded-2xl p-5 text-center text-xs"',
        )
        html = re.sub(
            r'<button type="button" id="btn-rt-gt" onclick="onReportTypeChange\(\'gt\'\)"[\s\S]*?</button>',
            '''<div id="btn-rt-gt"
                class="py-2.5 px-4 rounded-xl text-xs font-bold border flex items-center justify-between"
                style="background-color: var(--tma-accent-soft); border-color: var(--tma-accent); color: var(--tma-accent);">
                <span>✓ General Trade (GT)</span>
                <span class="text-[10px] font-semibold opacity-80">Auto-fixed</span>
              </div>''',
            html,
        )

        # Remove Sheet 2: Own Win-Lose Map completely & restore Sheet 1: Market Improvement Report active/visible
        html = re.sub(r'\s*<button type="button" id="btn-sheet-2"[\s\S]*?</button>', "", html)
        html = html.replace(
            'Excel (.xlsx) includes <strong>both sheets</strong> • PNG exports the <strong>active sheet</strong>',
            'Excel (.xlsx) &amp; PNG export for Market Improvement Report',
        )
        html = re.sub(r'\s*<!-- Product Matchup Filter \(visible on Sheet 2\) -->[\s\S]*?</div>\s*</div>', '\n      </div>', html, count=1)
        html = html.replace(
            '<div id="report-sheet1-wrap" class="hidden overflow-x-auto rounded-2xl border shadow-lg"',
            '<div id="report-sheet1-wrap" class="overflow-x-auto rounded-2xl border shadow-lg"',
        )
        html = re.sub(
            r'\s*<!-- Visual Sheet 2 Preview: Own Product Win / Lose Geospatial Map -->[\s\S]*?</div>\s*</div>',
            '',
            html,
        )
        html = html.replace('let activeReportSheet = "sheet2";', 'let activeReportSheet = "sheet1";')
        html = html.replace(
            'if (!b1 || !b2) return;',
            'if (!b1) return;\n      b1.style.backgroundColor = "var(--tma-accent-soft)";\n      b1.style.borderColor = "var(--tma-accent)";\n      b1.style.color = "var(--tma-accent)";\n      if (w1) w1.classList.remove("hidden");\n      if (w2) w2.classList.add("hidden");\n      if (fbar) fbar.classList.add("hidden");\n      if (!b2) return;',
        )

        # Add preview role toggle button next to @surveyor pill if not already present
        if 'id="tma-role-toggle"' not in html:
            html = html.replace(
                '<span id="user-badge"',
                '<button type="button" id="tma-role-toggle" onclick="togglePreviewRole()" title="Switch Admin (5400514256) vs User View" class="px-2.5 py-1 rounded-full text-[10px] font-bold border cursor-pointer transition-colors" style="background-color: var(--tma-accent-soft); border-color: var(--tma-accent); color: var(--tma-accent);">🛡️ Admin (5400514256)</button>\n        <span id="user-badge"',
            )

        # Inject Admin role access logic & call applyRoleAccessUI on boot
        if "const ADMIN_TELEGRAM_IDS = new Set([5400514256]);" not in html:
            html = html.replace(
                'window.addEventListener("DOMContentLoaded", () => {',
                ADMIN_ACCESS_JS + '\n    window.addEventListener("DOMContentLoaded", () => {',
            )
        if "applyRoleAccessUI();" not in html:
            html = html.replace(
                'initTelegramWebApp();',
                'initTelegramWebApp();\n      applyRoleAccessUI();',
            )
        if 'onReportTypeChange("gt");\n      switchTab("map");' not in html and 'onReportTypeChange("gt");\n      switchTab(isCurrentUserAdmin()' not in html:
            html = html.replace(
                'switchTab("map");',
                'onReportTypeChange("gt");\n      switchTab(isCurrentUserAdmin() ? "map" : "new");',
            )
        else:
            html = html.replace(
                'switchTab("map");',
                'switchTab(isCurrentUserAdmin() ? "map" : "new");',
            )
        if 'if (notify) showToast("Form cleared", "info");' in html and 'onReportTypeChange("gt");\n      if (notify) showToast("Form cleared", "info");' not in html:
            html = html.replace(
                'if (notify) showToast("Form cleared", "info");',
                'onReportTypeChange("gt");\n      if (notify) showToast("Form cleared", "info");',
            )
    else:
        # Clean cmfb_white_dashboard.html & modern_dashboard.html
        html = re.sub(r'[ \t]*<button[^>]*id="pill-horeca"[^>]*>.*?</button>\r?\n', "", html)
        html = html.replace(
            "Daily outlet coverage comparison across General Trade and HORECA",
            "Daily General Trade (GT) outlet coverage trajectory",
        )
        html = re.sub(
            r'[ \t]*<span class="flex items-center gap-1\.5 text-slate-600 font-medium">\s*<span class="w-3 h-3 rounded-md bg-indigo-500"></span> HORECA \(CS\)\s*</span>\r?\n',
            "",
            html,
        )
        html = re.sub(
            r"[ \t]*<!-- Area Fill HORECA -->[\s\S]*?<!-- Line Stroke HORECA -->[^\n]*\r?\n[^\n]*\r?\n",
            "",
            html,
        )
        html = html.replace("<!-- Segment HORECA (24%) -->", "<!-- Segment Wet Market & Trolley (24%) -->")
        html = html.replace("Local Eat & Coffee/Bakery", "Wet Market & Trolley")
        html = re.sub(r'[ \t]*<option value="HORECA">HORECA</option>\r?\n', "", html)
        html = re.sub(
            r'[ \t]*<option value="Local Eat">Local Eat / អាហារដ្ឋាន</option>\r?\n',
            '                <option value="Wet Market">Wet Market / ផ្សារ</option>\n                <option value="Trolley">Trolley / រទេះ</option>\n',
            html,
        )
        html = html.replace('channel: "HORECA",', 'channel: "GT",')
        html = html.replace('type: "Local Eat",', 'type: "Wet Market",')
        html = html.replace('type: "Coffee,Bakery",', 'type: "Trolley",')
        html = html.replace(
            'productSummary: "CB Pint: 10/10 • CBL Pint: 9/10",',
            'productSummary: "CB LITE: 10/10 • WURKZ: 9/10",',
        )
        html = re.sub(r',\s*"HORECA":\s*document\.getElementById\("pill-horeca"\)', "", html)
        html = re.sub(r"(\s*if \(!pills\[k\]\) return;)+", "\n        if (!pills[k]) return;", html)
        if "if (!pills[k]) return;" not in html:
            html = html.replace(
                "Object.keys(pills).forEach(k => {",
                "Object.keys(pills).forEach(k => {\n        if (!pills[k]) return;",
            )
        # Remove 3. PRODUCT BENCHMARK MATRIX (CMFB vs. Competitor Offtake Benchmark)
        html = re.sub(
            r"[ \t]*<!-- ==================== 3\. PRODUCT BENCHMARK MATRIX ==================== -->[\s\S]*?</section>\r?\n*",
            "",
            html,
        )
        # Remove 4. LIVE SUBMISSIONS TABLE (Recent Field Submissions)
        html = re.sub(
            r"[ \t]*<!-- ==================== 4\. LIVE SUBMISSIONS TABLE ==================== -->[\s\S]*?</section>\r?\n*",
            "",
            html,
        )
        # Guard renderTable & filterTable when #table-body is removed
        html = html.replace(
            'const tbody = document.getElementById("table-body");\n      tbody.innerHTML = "";',
            'const tbody = document.getElementById("table-body");\n      if (!tbody) return;\n      tbody.innerHTML = "";',
        )
        html = html.replace(
            'const region = document.getElementById("region-filter").value;',
            'const rEl = document.getElementById("region-filter");\n      const region = rEl ? rEl.value : "ALL";',
        )
    return html


def patch_file(path: Path, kml_str: str, communes_str: str, stations_json: str, logo_uri: str, is_standalone_dashboard: bool = False) -> None:
    html = path.read_text(encoding="utf-8")
    html = strip_horeca_and_clean(html, is_standalone_dashboard=is_standalone_dashboard)

    kml_const_line = f"    const KML_TERRITORIES = {kml_str};"
    if "const KML_TERRITORIES = " in html:
        s = html.index("    const KML_TERRITORIES = ")
        e = html.index("\n", s)
        html = html[:s] + kml_const_line + html[e:]
    else:
        kh_cities_idx = html.index("    const KH_CITIES = ")
        kh_cities_end = html.index("\n", kh_cities_idx)
        html = html[:kh_cities_end] + "\n" + kml_const_line + html[kh_cities_end:]

    view_html = NEW_VIEW_MAP_HTML.replace("__DEALER_LOGO_URI__", logo_uri)
    if is_standalone_dashboard:
        view_html = view_html.replace(
            '<section id="view-map" class="hidden space-y-5 spring-in">',
            '<section id="dashboard-winlose-map" class="space-y-5 animate-spring stagger-4">',
        ).replace(
            'onclick="downloadReportExcel()"',
            'onclick="window.location.href=\'/survey\'"',
        ).replace(
            "<span>Excel (.xlsx)</span>",
            "<span>Survey &amp; Excel</span>",
        )
    html = replace_block(
        html,
        "    <!-- ==================== VIEW 4: INTERACTIVE WIN / LOSE MAP DASHBOARD ==================== -->",
        "    </section>",
        view_html,
        include_end=True,
    )

    js_code = (
        NEW_MAP_DASHBOARD_JS_TEMPLATE
        .replace("__DEALER_STATIONS_JSON__", stations_json)
        .replace("__KML_COMMUNES_JSON__", communes_str)
        .replace("__DEALER_LOGO_URI__", logo_uri)
    )
    js_start = "    // ==================== VIEW 4:"
    js_end = "    // ==================== ADMIN ROLE-BASED ACCESS" if (not is_standalone_dashboard and "    // ==================== ADMIN ROLE-BASED ACCESS" in html) else '    window.addEventListener("DOMContentLoaded", () => {'
    html = replace_block(html, js_start, js_end, js_code + "\n\n", include_end=False)

    path.write_text(html, encoding="utf-8")
    print("Updated", path, path.stat().st_size, "bytes")


def main() -> None:
    kml_str = KML_JSON.read_text(encoding="utf-8").strip()
    communes_str = KML_COMMUNES_JSON.read_text(encoding="utf-8").strip() if KML_COMMUNES_JSON.exists() else "{}"
    stations = load_dealer_stations()
    stations_json = json.dumps(stations, separators=(",", ":"))
    logo_uri = load_dealer_logo_data_uri()
    print(f"Loaded {len(stations)} stations, KML communes ({len(communes_str)} bytes), logo ({len(logo_uri)} chars)")
    for p in (SURVEY_ARTIFACT, WEB_SURVEY, WEB_TMA):
        patch_file(p, kml_str, communes_str, stations_json, logo_uri, is_standalone_dashboard=False)
    for p in (WEB_DASHBOARD, DASHBOARD_ARTIFACT):
        patch_file(p, kml_str, communes_str, stations_json, logo_uri, is_standalone_dashboard=True)


if __name__ == "__main__":
    main()
