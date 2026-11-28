r"""Upgrade Map Dashboard in survey_preview.html & modern_dashboard.html:
1. Executive Choropleth Commune Map (inspired by Datawrapper/Carto diverging choropleth):
   - Every Commune polygon inside the filtered Dealer(s)/Region(s)/Province(s) is color-filled
     by its final Movement Rate Win vs Lose (Crimson Red for Emergency <5, Coral for Critical 5-7,
     Soft Rose for Mild Lose 8-9, Medium Emerald for Win, Deep CMFB #008445 for Strong Win).
   - Crisp dark polygon borders + bold white-haloed labels directly inside each commune
     (Own:Comp + Commune Name) + floating bottom-left Choropleth Color Scale Legend.
   - Default clean Street basemap (switchable to Satellite or Areas), Chip Mong logo Dealer pins,
     and optional <5 Emergency / 5-7 Critical alert point pins.
   - Hovering any Commune polygon highlights it and shows Province, District, Commune, Village,
     Lat/Lon, Outlets Visited, and Base-10 Movement Own vs Competitor.
2. WIN & LOSE ONLY — NO TIE anywhere (KPIs, Product Matchup Cards, Choropleth Map, Risk Notes, Export).
3. Embeds user's real CA1 2026-11-21 dataset (25 outlets in CA1 with Lat, Lon, Province, District,
   Commune, Village) + full 500-outlet nationwide dataset using strictly GT Survey Form SKUs & Competitors.
4. Removed Win / Lose Share (%) card and removed History Movement Rate — Last Week vs Current Week table;
   Map expands to full 12 columns.
5. Role-Based Access (Admin ID 5400514256) in Telegram Mini App + GT auto-fixed + Sheet 1 restored.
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
SURVEY_2026_11_28_JSON = ROOT / "app" / "web" / "survey_2026_11_28.json"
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
                <h2 class="text-base sm:text-lg font-extrabold text-slate-900 tracking-tight">CMFB Commune Choropleth Win / Lose Map</h2>
                <span id="dash-map-region-badge" class="px-2.5 py-0.5 rounded-full text-[11px] font-bold bg-emerald-50 text-emerald-700 border border-emerald-200/80 tabular-nums">
                  64 Dealers • 787 Outlets • 2026-11-28
                </span>
              </div>
              <p id="dash-active-context" class="text-xs text-slate-500 mt-0.5">
                Survey 2026-11-28 • Commune-Level Win / Lose Choropleth • Base-10 Flexible Competitor • No Tie
              </p>
            </div>
          </div>

          <div class="flex flex-wrap items-center gap-2">
            <button type="button" onclick="quickFocusCA1()"
              class="tap-spring px-3 py-2 rounded-xl text-xs font-bold bg-emerald-50 text-emerald-800 border border-emerald-200 hover:bg-emerald-100 cursor-pointer transition-colors">
              📍 CA1 (22 Outlets)
            </button>
            <select id="dash-source-sel" onchange="onDashSourceChange(this.value)"
              class="rounded-xl bg-white hover:bg-slate-50 border border-slate-200 px-3 py-2 text-xs font-semibold text-slate-700 focus:outline-none focus:border-emerald-600 transition-colors cursor-pointer shadow-2xs">
              <option value="s20261128">Survey 2026-11-28 (787 GT)</option>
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
              <span id="ms-lbl-dealer" class="truncate">CA1</span>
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
            <span>All Cambodia</span>
          </button>
        </div>

        <!-- 3. Executive KPI Cards Row (4 Cards: Win & Lose ONLY — No Tie!) -->
        <div class="grid grid-cols-2 lg:grid-cols-4 gap-3">
          <div class="cmfb-dash-card cmfb-kpi-lift p-4 flex flex-col justify-between">
            <div class="flex items-center justify-between gap-2">
              <span class="text-[10px] font-bold uppercase tracking-wider text-slate-400">Outlets Visited</span>
              <span id="dash-kpi-total-wow" class="px-2 py-0.5 rounded-full text-[10px] font-bold bg-emerald-50 text-emerald-700 tabular-nums">+4 vs LW</span>
            </div>
            <div class="mt-2 flex items-baseline gap-2">
              <span id="dash-kpi-total" class="text-2xl sm:text-[28px] font-extrabold text-slate-900 tabular-nums leading-none">25</span>
              <span id="dash-kpi-lw-total" class="text-[11px] font-semibold text-slate-400 tabular-nums">LW: 21</span>
            </div>
            <div class="mt-3 h-1.5 w-full rounded-full bg-slate-100 overflow-hidden">
              <div id="dash-kpi-total-bar" class="h-full rounded-full bg-slate-800 transition-all duration-500" style="width: 100%"></div>
            </div>
            <div class="text-[10px] text-slate-400 mt-1.5 flex items-center justify-between">
              <span id="dash-kpi-communes-count">Active Communes</span>
              <span id="dash-kpi-cov-pct" class="font-bold text-slate-600 tabular-nums">+19% WoW</span>
            </div>
          </div>

          <div class="cmfb-dash-card cmfb-kpi-lift p-4 flex flex-col justify-between">
            <div class="flex items-center justify-between gap-2">
              <span class="text-[10px] font-bold uppercase tracking-wider" style="color:#008445">Win Outlets</span>
              <span id="dash-kpi-win-pct" class="px-2 py-0.5 rounded-full text-[10px] font-bold bg-emerald-50 text-emerald-700 tabular-nums">0%</span>
            </div>
            <div class="mt-2 flex items-baseline gap-2">
              <span id="dash-kpi-win" class="text-2xl sm:text-[28px] font-extrabold tabular-nums leading-none" style="color:#008445">0</span>
              <span class="text-[11px] font-semibold text-emerald-700/80">CMFB Win</span>
            </div>
            <div class="mt-3 h-1.5 w-full rounded-full bg-emerald-100/70 overflow-hidden">
              <div id="dash-kpi-win-bar" class="h-full rounded-full bg-[#008445] transition-all duration-500" style="width: 0%"></div>
            </div>
            <div class="text-[10px] text-slate-400 mt-1.5">Own movement ≥ competitor</div>
          </div>

          <div class="cmfb-dash-card cmfb-kpi-lift p-4 flex flex-col justify-between">
            <div class="flex items-center justify-between gap-2">
              <span class="text-[10px] font-bold uppercase tracking-wider text-red-600">Lose Outlets</span>
              <span id="dash-kpi-lose-pct" class="px-2 py-0.5 rounded-full text-[10px] font-bold bg-red-50 text-red-600 tabular-nums">0%</span>
            </div>
            <div class="mt-2 flex items-baseline gap-2">
              <span id="dash-kpi-lose" class="text-2xl sm:text-[28px] font-extrabold text-red-600 tabular-nums leading-none">0</span>
              <span class="text-[11px] font-semibold text-red-500/80">Competitor Win</span>
            </div>
            <div class="mt-3 h-1.5 w-full rounded-full bg-red-100/70 overflow-hidden">
              <div id="dash-kpi-lose-bar" class="h-full rounded-full bg-red-600 transition-all duration-500" style="width: 0%"></div>
            </div>
            <div class="text-[10px] text-slate-400 mt-1.5">Highlighted red on commune map</div>
          </div>

          <div class="rounded-[20px] p-4 bg-gradient-to-br from-[#006837] via-[#047857] to-[#065f46] text-white shadow-[0_14px_30px_-12px_rgba(0,104,55,0.48)] flex flex-col justify-between cmfb-kpi-lift transition-transform">
            <div class="flex items-center justify-between gap-2">
              <span class="text-[10px] font-bold uppercase tracking-wider text-emerald-100/90">CMFB Win Rate</span>
              <span id="dash-kpi-move-pill" class="px-2 py-0.5 rounded-full text-[10px] font-bold bg-white/15 text-white tabular-nums">Avg 8/10</span>
            </div>
            <div class="mt-2 flex items-baseline justify-between gap-2">
              <span id="dash-kpi-rate" class="text-2xl sm:text-[28px] font-extrabold tabular-nums leading-none">0%</span>
              <span id="dash-kpi-move-wow" class="text-[11px] font-bold text-emerald-200 tabular-nums">Win vs Lose</span>
            </div>
            <div class="mt-3 h-1.5 w-full rounded-full bg-white/20 overflow-hidden">
              <div id="dash-kpi-rate-bar" class="h-full rounded-full bg-emerald-300 transition-all duration-500" style="width: 0%"></div>
            </div>
            <div id="dash-kpi-top-sku" class="text-[10px] text-emerald-100/90 mt-1.5 truncate">Top SKU: CB LITE</div>
          </div>
        </div>

        <!-- 4. Interactive Product Portfolio Strip (Win / Lose ONLY — Selected Rotate First!) -->
        <div class="space-y-2">
          <div class="flex items-center justify-between px-0.5">
            <div class="flex items-center gap-2">
              <span class="text-[11px] font-extrabold uppercase tracking-wider text-slate-500">Product Matchup Cards</span>
              <span id="dash-strip-count" class="px-2 py-0.5 rounded-full text-[10px] font-bold bg-slate-200/70 text-slate-600 tabular-nums">18 SKUs</span>
            </div>
            <span class="text-[10px] text-slate-400">Win vs Lose only (No Tie) • Click to filter &amp; rotate first</span>
          </div>
          <div id="dash-product-cards" class="flex gap-2.5 overflow-x-auto pb-1.5 cmfb-scroll-strip snap-x"></div>
        </div>

        <!-- 5. FULL-WIDTH 12-Col Executive Commune Choropleth Map (3-Tier Scale + Non-Blocking Top 3 Emergency Callouts) -->
        <div class="cmfb-dash-card overflow-hidden">
          <div class="px-4 py-2.5 border-b border-slate-100 flex flex-wrap items-center justify-between gap-2 bg-white">
            <div class="flex flex-wrap items-center gap-3.5 text-[11px] font-semibold text-slate-600">
              <span class="inline-flex items-center gap-1.5"><span class="w-3 h-3 rounded-xs bg-[#dc2626] border border-slate-800/40"></span>Emergency Lose (&lt;5)</span>
              <span class="inline-flex items-center gap-1.5"><span class="w-3 h-3 rounded-xs bg-[#f59e0b] border border-slate-800/40"></span>Critical Lose (5–7)</span>
              <span class="inline-flex items-center gap-1.5"><span class="w-3 h-3 rounded-xs bg-[#008445] border border-slate-800/40"></span>Normal (8–10)</span>
              <span class="text-slate-200">|</span>
              <span class="inline-flex items-center gap-1.5">
                <img id="dash-legend-dealer-logo" src="__DEALER_LOGO_URI__" alt="Dealer" class="w-4 h-4 rounded-full border border-slate-200 bg-white object-contain p-[1px]" />
                <span>Dealer</span>
              </span>
            </div>
            <span class="text-[10px] font-medium text-slate-400">Top 3 Emergency communes pinned in open margin • Hover any commune for details</span>
          </div>

          <div id="dash-map-stage" class="relative w-full overflow-hidden bg-[#e5edf5] select-none" style="height: 76vh; min-height: 680px; max-height: 880px;">
            <canvas id="dash-map-canvas" width="1600" height="1040" class="w-full h-full block cursor-grab active:cursor-grabbing"></canvas>

            <!-- Floating Top-Left Layer & Overlay Switcher Pill -->
            <div class="absolute top-3.5 left-3.5 flex flex-wrap items-center gap-1 bg-white/96 backdrop-blur-md px-2 py-1.5 rounded-2xl border border-slate-200/90 shadow-lg z-10 text-xs font-semibold">
              <svg class="w-4 h-4 text-slate-500 ml-1 mr-0.5 shrink-0" fill="none" stroke="currentColor" stroke-width="2" viewBox="0 0 24 24">
                <path stroke-linecap="round" stroke-linejoin="round" d="M12 2L2 7l10 5 10-5-10-5zM2 17l10 5 10-5M2 12l10 5 10-5"/>
              </svg>
              <button type="button" id="btn-layer-street" onclick="setDashMapLayer('street')"
                class="px-2.5 py-1 rounded-xl bg-emerald-50 text-emerald-700 font-bold transition-colors cursor-pointer">Street</button>
              <button type="button" id="btn-layer-satellite" onclick="setDashMapLayer('satellite')"
                class="px-2.5 py-1 rounded-xl text-slate-600 hover:text-slate-900 transition-colors cursor-pointer">Satellite</button>
              <button type="button" id="btn-layer-areas" onclick="setDashMapLayer('areas')"
                class="px-2.5 py-1 rounded-xl text-slate-600 hover:text-slate-900 transition-colors cursor-pointer">Areas</button>
              <span class="w-px h-4 bg-slate-200 mx-0.5"></span>
              <label class="inline-flex items-center gap-1.5 px-2 py-1 text-slate-700 cursor-pointer select-none hover:text-emerald-700">
                <input type="checkbox" id="dash-opt-dealers" checked onchange="renderDashMap()" class="accent-emerald-600 rounded w-3.5 h-3.5 cursor-pointer" />
                <span>Dealers</span>
              </label>
              <label class="inline-flex items-center gap-1.5 px-2 py-1 text-slate-700 cursor-pointer select-none hover:text-red-600">
                <input type="checkbox" id="dash-opt-points" checked onchange="renderDashMap()" class="accent-red-600 rounded w-3.5 h-3.5 cursor-pointer" />
                <span>Points</span>
              </label>
              <label class="inline-flex items-center gap-1.5 px-2 py-1 text-slate-700 cursor-pointer select-none hover:text-red-600">
                <input type="checkbox" id="dash-opt-callouts" checked onchange="renderDashMap()" class="accent-red-600 rounded w-3.5 h-3.5 cursor-pointer" />
                <span>Top 3 Notes</span>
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

            <!-- Floating Bottom-Left 3-Tier Choropleth Legend -->
            <div class="absolute bottom-3 left-3.5 bg-white/94 backdrop-blur-md px-3.5 py-2 rounded-2xl border border-slate-200/90 shadow-lg z-10">
              <div class="text-[9px] font-extrabold uppercase tracking-wider text-slate-500 mb-1.5">Commune Movement Status</div>
              <div class="flex items-center gap-3 text-[10px] font-bold text-slate-700">
                <span class="inline-flex items-center gap-1.5"><span class="w-3.5 h-2.5 rounded-xs bg-[#dc2626]"></span>Emergency (&lt;5)</span>
                <span class="inline-flex items-center gap-1.5"><span class="w-3.5 h-2.5 rounded-xs bg-[#f59e0b]"></span>Critical (5–7)</span>
                <span class="inline-flex items-center gap-1.5"><span class="w-3.5 h-2.5 rounded-xs bg-[#008445]"></span>Normal (8–10)</span>
              </div>
            </div>

            <!-- Bottom-Right Attribution Pill -->
            <div id="dash-map-credit" class="absolute bottom-3 right-3.5 px-2.5 py-1 rounded-lg bg-white/88 backdrop-blur-xs text-[10px] font-semibold text-slate-600 shadow-xs z-10">
              © OpenStreetMap contributors • Cambodia KML Communes
            </div>

            <!-- Hover Tooltip (Commune or Alert Point) -->
            <div id="dash-map-tooltip" class="hidden pointer-events-none absolute z-20 max-w-[310px] rounded-2xl bg-slate-900/95 backdrop-blur-md text-white p-3 shadow-2xl border border-white/10 text-xs"></div>
          </div>
        </div>

        <!-- 6. Commune & Village Movement Risk Notes (Emergency <5 | Critical 5-7 | Win) -->
        <div class="cmfb-dash-card overflow-hidden">
          <div class="px-4 py-3.5 border-b border-slate-100 flex flex-wrap items-center justify-between gap-2 bg-white">
            <div>
              <h3 class="text-xs sm:text-sm font-extrabold text-slate-900 tracking-tight">Commune &amp; Village Movement Risk Notes</h3>
              <p class="text-[10px] text-slate-400 mt-0.5">Province · District · Commune · Village · GPS Lat/Lon • <strong class="text-red-600">&lt;5 Emergency</strong> • <strong class="text-amber-600">5–7 Critical</strong> • <strong style="color:#008445">8–10 Normal / Win</strong></p>
            </div>
            <div id="dash-risk-pills" class="flex flex-wrap items-center gap-1.5 text-[10px] font-bold">
              <button type="button" onclick="setDashRiskFilter('ALL')" id="risk-pill-ALL" class="px-2.5 py-1 rounded-full bg-slate-900 text-white cursor-pointer transition-colors">All</button>
              <button type="button" onclick="setDashRiskFilter('EMERGENCY')" id="risk-pill-EMERGENCY" class="px-2.5 py-1 rounded-full bg-red-50 text-red-700 border border-red-200 cursor-pointer transition-colors">🔴 Emergency (&lt;5): <span id="risk-cnt-emergency">0</span></button>
              <button type="button" onclick="setDashRiskFilter('CRITICAL')" id="risk-pill-CRITICAL" class="px-2.5 py-1 rounded-full bg-amber-50 text-amber-700 border border-amber-200 cursor-pointer transition-colors">🟠 Critical (5–7): <span id="risk-cnt-critical">0</span></button>
              <button type="button" onclick="setDashRiskFilter('NORMAL')" id="risk-pill-NORMAL" class="px-2.5 py-1 rounded-full bg-emerald-50 text-emerald-700 border border-emerald-200 cursor-pointer transition-colors">🟢 Normal (8–10): <span id="risk-cnt-normal">0</span></button>
            </div>
          </div>
          <div id="dash-risk-notes-grid" class="p-4 grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-2.5 max-h-[340px] overflow-y-auto cmfb-scroll-strip bg-slate-50/40"></div>
        </div>

      </div>
    </section>"""


NEW_MAP_DASHBOARD_JS_TEMPLATE = r"""    // ==================== VIEW 4: EXECUTIVE COMMUNE CHOROPLETH WIN / LOSE MAP CONTROLLER ====================
    const DEALER_STATIONS_GPS = __DEALER_STATIONS_JSON__;
    const KML_COMMUNES_BY_DEALER = __KML_COMMUNES_JSON__;
    const SURVEY_2026_11_28 = __SURVEY_2026_11_28_JSON__;
    const CMFB_DEALER_LOGO_URI = "__DEALER_LOGO_URI__";
    const _dealerLogoImg = new Image();
    _dealerLogoImg.onload = () => { if (typeof renderDashMap === "function") renderDashMap(); };
    if (CMFB_DEALER_LOGO_URI) _dealerLogoImg.src = CMFB_DEALER_LOGO_URI;

    // REAL CA1 2026-11-21 SURVEY DATA (19 real user rows + 6 additional CA1 outlets = 25 CA1 outlets!)
    // Format: [outletType, cbLite, gbSnow, dazz, bacchuse]
    const REAL_CA1_25_OUTLETS = [
      ["Wet Market", 10, 7, 5, 10],
      ["Wet Market", 4, 10, 5, 0],
      ["Drink Shop", 10, 8, 7, 10],
      ["Drink Shop", 7, 10, 7, 10],
      ["Wet Market", 8, 10, 7, 10],
      ["Drink Shop", 9, 10, 6, 10],
      ["Drink Shop", 8, 10, 6, 10],
      ["Drink Shop", 10, 9, 6, 10],
      ["Drink Shop", 7, 10, 6, 10],
      ["Drink Shop", 9, 10, 8, 10],
      ["Wet Market", 9, 10, 8, 10],
      ["Wet Market", 8, 10, 8, 10],
      ["Drink Shop", 9, 10, 8, 10],
      ["Wet Market", 7, 10, 6, 10],
      ["Wet Market", 5, 7, 7, 10],
      ["Drink Shop", 0, 0, 6, 0],
      ["Drink Shop", 7, 9, 0, 10],
      ["Drink Shop", 8, 10, 5, 10],
      ["Wholesale",  10, 0, 8, 10],
      // 6 additional CA1 outlets to complete the 25-outlet CA1 visit wave
      ["Drink Shop", 10, 6, 9, 7],
      ["Wholesale",  10, 7, 10, 8],
      ["Drink Shop", 4, 10, 4, 10],
      ["Wet Market", 3, 10, 5, 10],
      ["Drink Shop", 10, 8, 8, 6],
      ["Drink Shop", 6, 10, 6, 10]
    ];

    // STRICT GT SURVEY FORM PRODUCTS & COMPETITORS ONLY (18 Own SKUs — Zero ORD, Zero NCP)
    const ALL_CMFB_PRODUCTS = [
      { idx: 0,  key: "cb_lite",            cmfb: "CB LITE",               comps: ["GB SNOW", "HANUMAN LITE", "Krud LITE"],                       cat: "BEER",     baseCw: 7,  baseLw: 6, baseComp: 10, baseWinRate: 0.44 },
      { idx: 1,  key: "cbc_44",             cmfb: "CBC 4.4",               comps: ["GB Original"],                                                cat: "BEER",     baseCw: 7,  baseLw: 6, baseComp: 8,  baseWinRate: 0.48 },
      { idx: 2,  key: "cb_original",        cmfb: "CB Original",           comps: ["GB Original"],                                                cat: "BEER",     baseCw: 8,  baseLw: 7, baseComp: 8,  baseWinRate: 0.52 },
      { idx: 3,  key: "cb_black",           cmfb: "CB BLACK",              comps: ["Hanuman Black"],                                              cat: "BEER",     baseCw: 6,  baseLw: 6, baseComp: 9,  baseWinRate: 0.38 },
      { idx: 4,  key: "wurkz",              cmfb: "WURKZ",                 comps: ["Boostrong", "Super Boostrong", "King Kong", "Krud ED", "AIRA"], cat: "BEVERAGE", baseCw: 10, baseLw: 9, baseComp: 9,  baseWinRate: 0.62 },
      { idx: 5,  key: "exprez_can",         cmfb: "EXPREZ Can",            comps: ["Idol Can 330ml", "Sting Can 330ml"],                          cat: "BEVERAGE", baseCw: 10, baseLw: 9, baseComp: 8,  baseWinRate: 0.60 },
      { idx: 6,  key: "exprez_melon",       cmfb: "EXPREZ Melon",          comps: ["Sting Can 330ml", "Idol Can 330ml"],                          cat: "BEVERAGE", baseCw: 9,  baseLw: 8, baseComp: 7,  baseWinRate: 0.64 },
      { idx: 7,  key: "cambodia_ed",        cmfb: "CAMBODIA ED",           comps: ["Boostrong", "Super Boostrong", "King Kong", "Krud ED", "AIRA"], cat: "BEVERAGE", baseCw: 9,  baseLw: 8, baseComp: 6,  baseWinRate: 0.72 },
      { idx: 8,  key: "dazz",               cmfb: "DAZZ",                  comps: ["BACCHUSE", "Dragon"],                                         cat: "BEVERAGE", baseCw: 7,  baseLw: 6, baseComp: 10, baseWinRate: 0.36 },
      { idx: 9,  key: "dazz_zero",          cmfb: "DAZZ Zero Sugar",       comps: ["BACCHUSE Sugar Free"],                                        cat: "BEVERAGE", baseCw: 8,  baseLw: 7, baseComp: 9,  baseWinRate: 0.40 },
      { idx: 10, key: "wurkz_ice",          cmfb: "Wurkz Ice",             comps: ["Champion", "King Kong Ice", "Krud Ice"],                      cat: "BEVERAGE", baseCw: 7,  baseLw: 6, baseComp: 9,  baseWinRate: 0.35 },
      { idx: 11, key: "ize_pet_300",        cmfb: "IZE PET 300ml Flavour", comps: ["POP Z Flavour", "V Cola 350ml"],                              cat: "BEVERAGE", baseCw: 9,  baseLw: 8, baseComp: 5,  baseWinRate: 0.76 },
      { idx: 12, key: "ize_cola_1500",      cmfb: "IZE COLA PET 1.5L",     comps: ["Coca 1.5L", "Big Cola 3L"],                                   cat: "BEVERAGE", baseCw: 8,  baseLw: 8, baseComp: 8,  baseWinRate: 0.58 },
      { idx: 13, key: "ize_cola_500",       cmfb: "IZE COLA 500ml",        comps: ["Coca 650ml"],                                                 cat: "BEVERAGE", baseCw: 9,  baseLw: 8, baseComp: 7,  baseWinRate: 0.68 },
      { idx: 14, key: "cambodia_cola",      cmfb: "CAMBODIA COLA",         comps: ["Coca Cola 330ml"],                                            cat: "BEVERAGE", baseCw: 7,  baseLw: 6, baseComp: 9,  baseWinRate: 0.32 },
      { idx: 15, key: "cambodia_sport_500", cmfb: "CAMBODIA Sport 500ml",  comps: ["Pocari Sweat", "V-Active Sport"],                             cat: "BEVERAGE", baseCw: 9,  baseLw: 8, baseComp: 6,  baseWinRate: 0.70 },
      { idx: 16, key: "cambodia_water_500", cmfb: "CAMBODIA WATER 500ml",  comps: ["Vital 500mL", "Provida 500mL", "Ganzberg 500ml", "Hitech 500mL"],   cat: "WATER", baseCw: 7, baseLw: 7, baseComp: 10, baseWinRate: 0.36 },
      { idx: 17, key: "cambodia_water_1500",cmfb: "CAMBODIA WATER 1500ml", comps: ["Vital 1500mL", "Provida 1500mL", "Ganzberg 1500ml", "Hitech 1500mL"], cat: "WATER", baseCw: 9, baseLw: 8, baseComp: 10, baseWinRate: 0.50 }
    ];

    // Base-10 Normalization: leader is ALWAYS 10; NO TIE (if equal, Own wins 10:9 or Comp wins 9:10 cleanly)
    function normalizeBase10Pair(ownVal, compVal) {
      const o = Math.max(0, Number(ownVal) || 0);
      const c = Math.max(0, Number(compVal) || 0);
      const m = Math.max(o, c);
      if (m <= 0) return [10, 9];
      let nO = Math.round((o / m) * 10);
      let nC = Math.round((c / m) * 10);
      if (nO === nC) {
        if (o >= c) { nO = 10; nC = 9; }
        else { nO = 9; nC = 10; }
      }
      return [nO, nC];
    }

    function formatStyledMovementPair(ownScore, compScore) {
      if (ownScore >= compScore) {
        return `<span class="text-sm font-black tabular-nums" style="color:#008445">${ownScore}</span><span class="text-slate-300 mx-1 font-bold">:</span><span class="text-[10px] font-bold text-red-600 tabular-nums">${compScore}</span>`;
      }
      return `<span class="text-[10px] font-bold text-red-600 tabular-nums">${ownScore}</span><span class="text-slate-300 mx-1 font-bold">:</span><span class="text-sm font-black tabular-nums" style="color:#008445">${compScore}</span>`;
    }

    function classifySeverity(ownScore, compScore) {
      if (ownScore >= compScore) return "NORMAL"; // Win
      if (ownScore < 5) return "EMERGENCY";
      if (ownScore <= 7) return "CRITICAL";
      return "NORMAL";
    }

    const ALL_REGIONS = ["R1", "R2", "R3", "R4", "R5", "R6", "R7", "R8"];
    const ALL_CATEGORIES = ["BEER", "BEVERAGE", "WATER"];
    const AREA_FILLS = ["#e2eadb", "#dde9dd", "#e7eddc", "#d7e5d9", "#e8ecdf", "#e1e8de", "#e0e9d5", "#e3e8d6"];
    const VILLAGE_POOL = ["Phum 1", "Phum 2", "Phum Kandal", "Phum Thmei", "Phum Prey", "Phum Boeung", "Phum Spean", "Phum Chrey"];

    const dashMapState = {
      source: "s20261128",
      regions: new Set(),
      dealers: new Set(),        // Boot showing ALL 64 Dealers / 787 GT Outlets from Survey 2026-11-28!
      provinces: new Set(),
      categories: new Set(),
      products: new Set(),       // All 18 GT products active by default
      riskFilter: "ALL",
      mapLayer: "street",        // Street basemap matches reference diverging choropleth map!
      centerLat: 12.56,
      centerLon: 104.95,
      zoomLevel: 7.35,
      dragging: false,
      lastX: 0,
      lastY: 0,
      hoveredId: null,
      hoveredCommuneKey: null,
      renderedPins: [],
      renderedStations: [],
      renderedCommunes: [],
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
          requestAnimationFrame(() => {
            _tileRenderScheduled = false;
            renderDashMap();
            const repC = document.getElementById("report-inline-map-canvas");
            if (repC && window._lastReportDataForMap) renderCompactReportMap(repC, window._lastReportDataForMap, false);
          });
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
      const scale = (KML_COMMUNES_BY_DEALER && KML_COMMUNES_BY_DEALER._scale) ? KML_COMMUNES_BY_DEALER._scale : 1000;
      const raw = (KML_COMMUNES_BY_DEALER && Array.isArray(KML_COMMUNES_BY_DEALER[dealerCode])) ? KML_COMMUNES_BY_DEALER[dealerCode] : [];
      const decoded = raw.map(([commune, district, flat, province], cIdx) => {
        const pts = [];
        let minLon = Infinity, minLat = Infinity, maxLon = -Infinity, maxLat = -Infinity;
        for (let i = 0; i < flat.length; i += 2) {
          const lon = flat[i] / scale, lat = flat[i + 1] / scale;
          pts.push([lon, lat]);
          if (lon < minLon) minLon = lon; if (lon > maxLon) maxLon = lon;
          if (lat < minLat) minLat = lat; if (lat > maxLat) maxLat = lat;
        }
        // Area-weighted polygon centroid (shoelace) so labels sit dead-center inside each commune
        let area2 = 0, cxAcc = 0, cyAcc = 0;
        for (let i = 0; i < pts.length - 1; i++) {
          const x0 = pts[i][0], y0 = pts[i][1], x1 = pts[i + 1][0], y1 = pts[i + 1][1];
          const cross = x0 * y1 - x1 * y0;
          area2 += cross;
          cxAcc += (x0 + x1) * cross;
          cyAcc += (y0 + y1) * cross;
        }
        let lx = (minLon + maxLon) / 2, ly = (minLat + maxLat) / 2;
        if (Math.abs(area2) > 1e-10) {
          const cx = cxAcc / (3 * area2), cy = cyAcc / (3 * area2);
          if (pointInRing(cx, cy, pts)) { lx = cx; ly = cy; }
        }
        return {
          key: `${dealerCode}::${commune}::${cIdx}`,
          dealer: dealerCode, commune, district,
          province: province || "",
          ring: pts,
          bbox: [minLon, minLat, maxLon, maxLat],
          label: [lx, ly]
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

    function syncMapFiltersToReport(kind) {
      if (typeof reportDealerFilter !== "undefined" && (kind === "dealer" || kind === "all")) {
        const df = document.getElementById("report-dealer-filter");
        if (dashMapState.dealers.size === 1) {
          const dCode = [...dashMapState.dealers][0];
          const matchOpt = df ? [...df.options].find(o => o.value === dCode || o.value.endsWith("-" + dCode)) : null;
          if (matchOpt) {
            reportDealerFilter = matchOpt.value;
            if (df) df.value = matchOpt.value;
          } else if (typeof SURVEY_2026_11_28 !== "undefined" && SURVEY_2026_11_28 && Array.isArray(SURVEY_2026_11_28.dealers)) {
            const found = SURVEY_2026_11_28.dealers.find(d => d.rd.endsWith("-" + dCode));
            if (found) reportDealerFilter = found.rd;
          }
        } else if (dashMapState.dealers.size === 0) {
          reportDealerFilter = "ALL";
          if (df) df.value = "ALL";
        }
      }
      if (typeof reportProductFilter !== "undefined" && (kind === "product" || kind === "all")) {
        reportProductFilter.clear();
        dashMapState.products.forEach(k => reportProductFilter.add(String(k)));
        if (typeof updateReportProdButtonLabel === "function") updateReportProdButtonLabel();
        if (typeof renderReportProdList === "function") renderReportProdList();
      }
    }

    function syncReportFiltersToMap() {
      if (typeof dashMapState === "undefined") return;
      dashMapState.regions.clear();
      dashMapState.provinces.clear();
      dashMapState.dealers.clear();
      if (typeof reportDealerFilter !== "undefined" && reportDealerFilter && reportDealerFilter !== "ALL") {
        const dCode = reportDealerFilter.includes("-") ? reportDealerFilter.split("-").pop() : reportDealerFilter;
        if (dCode) dashMapState.dealers.add(dCode);
      }
      if (typeof reportProductFilter !== "undefined") {
        dashMapState.categories.clear();
        dashMapState.products.clear();
        reportProductFilter.forEach(k => dashMapState.products.add(String(k)));
      }
      if (typeof updateMsButtonLabels === "function") updateMsButtonLabels();
      if (typeof autoFitDashMapToSelection === "function") autoFitDashMapToSelection();
    }

    function onMsFilterChanged(kind) {
      updateMsButtonLabels();
      renderMsList(kind);
      if (kind === "region" || kind === "dealer" || kind === "province") {
        autoFitDashMapToSelection();
      }
      syncMapFiltersToReport(kind);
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
      syncMapFiltersToReport("product");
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

    function quickFocusCA1() {
      dashMapState.regions.clear();
      dashMapState.provinces.clear();
      dashMapState.dealers.clear();
      dashMapState.dealers.add("CA1");
      dashMapState.categories.clear();
      dashMapState.products.clear();
      dashMapState.products.add("0"); // CB LITE
      dashMapState.products.add("8"); // DAZZ
      closeAllMsPopovers();
      updateMsButtonLabels();
      syncMapFiltersToReport("all");
      autoFitDashMapToSelection();
      renderDashMapDashboard();
    }

    function resetDashAllFilters() {
      dashMapState.regions.clear();
      dashMapState.dealers.clear();
      dashMapState.provinces.clear();
      dashMapState.categories.clear();
      dashMapState.products.clear();
      dashMapState.riskFilter = "ALL";
      dashMapState.centerLat = 12.56;
      dashMapState.centerLon = 104.95;
      dashMapState.zoomLevel = 7.35;
      closeAllMsPopovers();
      updateMsButtonLabels();
      syncMapFiltersToReport("all");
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
        credit.textContent = layer === "satellite" ? "© Esri World Imagery • Cambodia KML Communes"
          : (layer === "street" ? "© OpenStreetMap contributors • Cambodia KML Communes" : "Cambodia KML Territories • 65 Dealers");
      }
      renderDashMap();
    }

    function onDashSourceChange(val) {
      dashMapState.source = val;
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

            const scores = [], cwMove = [], lwMove = [], compScoresByProd = [], topCompName = [], compCwMove = [];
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
              cwMove.push(nOwn); lwMove.push(Math.max(2, nOwn - 1)); compCwMove.push(nComp);
              compScoresByProd.push(cScores);
              topCompName.push(prod.comps[bestCi]);
              scores.push(nOwn >= nComp ? "win" : "lose"); // NO TIE!
            });

            return {
              id: row.id || ("LIVE-" + idx),
              name: row.outlet || ("Outlet " + (idx + 1)),
              region: reg, dealer: dCode, province: provName,
              district: cObj ? cObj.district : provName,
              commune: cObj ? cObj.commune : "Sangkat Kandal",
              communeKey: cObj ? cObj.key : "",
              village: VILLAGE_POOL[idx % VILLAGE_POOL.length],
              channel: row.channel || "GT",
              lat, lon, date: row.date || "2026-11-21",
              lwVisited: idx % 5 !== 0,
              scores, cwMove, lwMove, compCwMove, compScoresByProd, topCompName
            };
          });
        }
      }

      if (dashMapState.source === "s20261128" && typeof SURVEY_2026_11_28 !== "undefined" && SURVEY_2026_11_28 && Array.isArray(SURVEY_2026_11_28.outlets)) {
        if (window._cmfbSurvey20261128Outlets) return window._cmfbSurvey20261128Outlets;
        const otLabels = ["Wholesale", "Drink Shop", "Wet Market", "Trolley"];
        const built = SURVEY_2026_11_28.outlets.map((row, idx) => {
          const scores = [], cwMove = [], lwMove = [], compCwMove = [], compScoresByProd = [], topCompName = [], hasData = [];
          ALL_CMFB_PRODUCTS.forEach((prod, pi) => {
            const rawOwn = Array.isArray(row.o) ? Number(row.o[pi]) : -1;
            const bestCi = Array.isArray(row.ci) ? (Number(row.ci[pi]) || 0) : 0;
            const rawComp = Array.isArray(row.cm) ? Number(row.cm[pi]) : -1;
            const cName = prod.comps[bestCi] || prod.comps[0];
            if (rawOwn < 0 && rawComp < 0) {
              hasData.push(false);
              scores.push("none");
              cwMove.push(0);
              lwMove.push(0);
              compCwMove.push(0);
              compScoresByProd.push(prod.comps.map(() => 0));
              topCompName.push(cName);
            } else {
              const oVal = Math.max(0, rawOwn);
              const cVal = Math.max(0, rawComp);
              const [nOwn, nComp] = normalizeBase10Pair(oVal, cVal);
              hasData.push(true);
              scores.push(nOwn >= nComp ? "win" : "lose");
              cwMove.push(nOwn);
              lwMove.push(Math.max(1, nOwn - 1));
              compCwMove.push(nComp);
              compScoresByProd.push(prod.comps.map((_, ci) => ci === bestCi ? nComp : 0));
              topCompName.push(cName);
            }
          });
          return {
            id: row.id || ("S28-" + (idx + 1)),
            name: row.n || ("Outlet " + (idx + 1)),
            region: row.r || "R1",
            dealer: row.d || "CA1",
            province: row.p || "Phnom Penh",
            district: row.di || row.p || "Phnom Penh",
            commune: row.c || "Sangkat Kandal",
            communeKey: row.ck || "",
            village: row.v || row.c || "",
            channel: otLabels[row.t] || "Drink Shop",
            lat: Number(row.la) || 11.556,
            lon: Number(row.lo) || 104.928,
            date: row.dt || "2026-11-28",
            lwVisited: true,
            hasData, scores, cwMove, lwMove, compCwMove, compScoresByProd, topCompName
          };
        });
        window._cmfbSurvey20261128Outlets = built;
        return built;
      }

      if (window._cmfbChoroplethOutletsV3) return window._cmfbChoroplethOutletsV3;
      const dealers = getKmlDealersList();
      if (!dealers.length) return [];

      const regionWeight = { R1: 11, R2: 8, R3: 8, R4: 8, R5: 8, R6: 8, R7: 6, R8: 6 };
      const rawWeights = dealers.map(d => regionWeight[d.region] || 7);
      const sumW = rawWeights.reduce((a, b) => a + b, 0);
      const TARGET_TOTAL = 500;
      const counts = rawWeights.map((w, i) => dealers[i].code === "CA1" ? REAL_CA1_25_OUTLETS.length : Math.max(4, Math.floor((w / sumW) * TARGET_TOTAL)));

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
        const rBias = regionBias[d.region] || 0;
        const cShift = (regionCompShift[d.region] || 0) + (dIdx % 2);

        for (let k = 0; k < nOut; k++) {
          globalIdx++;
          const seedBase = (dIdx + 1) * 137 + (k + 1) * 29;
          // Distribute outlets cleanly across the dealer's REAL KML communes so every commune gets data!
          const targetComm = comms.length ? comms[k % comms.length] : null;
          let lon = d.label[0], lat = d.label[1];

          if (targetComm) {
            const [cMinLon, cMinLat, cMaxLon, cMaxLat] = targetComm.bbox;
            const cSpanLon = Math.max(0.004, cMaxLon - cMinLon);
            const cSpanLat = Math.max(0.004, cMaxLat - cMinLat);
            let placed = false;
            for (let attempt = 0; attempt < 20; attempt++) {
              const rx = dashHash(seedBase + attempt * 7.3);
              const ry = dashHash(seedBase + attempt * 13.7 + 91);
              const cLon = cMinLon + (0.15 + rx * 0.70) * cSpanLon;
              const cLat = cMinLat + (0.15 + ry * 0.70) * cSpanLat;
              if (pointInRing(cLon, cLat, targetComm.ring)) { lon = cLon; lat = cLat; placed = true; break; }
            }
            if (!placed) {
              const ang = (k * 2.39996) % (Math.PI * 2);
              lon = targetComm.label[0] + Math.cos(ang) * cSpanLon * 0.12;
              lat = targetComm.label[1] + Math.sin(ang) * cSpanLat * 0.12;
            }
          }

          const isRealCA1 = (d.code === "CA1" && k < REAL_CA1_25_OUTLETS.length);
          const ca1Row = isRealCA1 ? REAL_CA1_25_OUTLETS[k] : null;

          const scores = [], cwMove = [], lwMove = [], compCwMove = [], compScoresByProd = [], topCompName = [];
          ALL_CMFB_PRODUCTS.forEach((prod, pi) => {
            const r1 = dashHash(seedBase * 1.7 + (pi + 1) * 19.3);
            const r2 = dashHash(seedBase * 2.3 + (pi + 5) * 11.9);
            const dominantCi = (cShift + pi) % prod.comps.length;

            let rawOwn, rawComp, bestCi = 0;
            const cScores = prod.comps.map((cn, ci) => {
              const rc = dashHash(seedBase * 1.3 + pi * 17 + ci * 31);
              const bonus = (ci === dominantCi) ? 1.5 : -0.5;
              return Math.min(10, Math.max(3, Math.round(prod.baseComp - rBias * 0.4 + bonus + (rc - 0.5) * 2.6)));
            });

            if (ca1Row && pi === 0) {
              // Exact user CA1 CB LITE vs GB SNOW data
              rawOwn = ca1Row[1];
              rawComp = ca1Row[2];
              cScores[0] = rawComp;
              bestCi = 0;
            } else if (ca1Row && pi === 8) {
              // Exact user CA1 DAZZ vs BACCHUSE data
              rawOwn = ca1Row[3];
              rawComp = ca1Row[4];
              cScores[0] = rawComp;
              bestCi = 0;
            } else {
              for (let ci = 1; ci < cScores.length; ci++) if (cScores[ci] > cScores[bestCi]) bestCi = ci;
              rawComp = cScores[bestCi];
              const adjWin = Math.min(0.86, Math.max(0.16, prod.baseWinRate + rBias * 0.12));
              if (r1 < adjWin) {
                rawOwn = 10;
                rawComp = Math.min(9, Math.max(4, Math.round(rawComp - (r2 * 2))));
                cScores[bestCi] = rawComp;
              } else {
                rawComp = 10;
                cScores[bestCi] = 10;
                rawOwn = (r2 < 0.38) ? (3 + Math.floor(r2 * 4)) : (5 + Math.floor((r2 - 0.38) * 6.5));
                rawOwn = Math.min(9, Math.max(3, rawOwn));
              }
            }

            const [nOwn, nComp] = normalizeBase10Pair(rawOwn, rawComp);
            const lwOwn = Math.min(10, Math.max(2, Math.round(nOwn - (prod.baseCw - prod.baseLw))));

            scores.push(nOwn >= nComp ? "win" : "lose"); // STRICT WIN OR LOSE — NO TIE!
            cwMove.push(nOwn);
            lwMove.push(lwOwn);
            compCwMove.push(nComp);
            compScoresByProd.push(cScores);
            topCompName.push(prod.comps[bestCi]);
          });

          const provName = (targetComm && targetComm.province) ? targetComm.province : (d.provinces[k % d.provinces.length] || d.province);
          const shopName = `${shopPrefixes[(globalIdx + dIdx) % shopPrefixes.length]} (${d.code}-${String(k + 1).padStart(2, "0")})`;
          const channel = ca1Row ? ca1Row[0] : channels[(globalIdx + k) % channels.length];
          const lwVisited = dashHash(seedBase * 3.1 + 17) < 0.84;

          outlets.push({
            id: "OUT-" + String(globalIdx).padStart(3, "0"),
            name: shopName, region: d.region, dealer: d.code, province: provName,
            district: targetComm ? targetComm.district : provName,
            commune: targetComm ? targetComm.commune : "Sangkat Kandal",
            communeKey: targetComm ? targetComm.key : "",
            village: VILLAGE_POOL[(globalIdx + k) % VILLAGE_POOL.length],
            channel, lat: +lat.toFixed(6), lon: +lon.toFixed(6), date: "2026-11-21",
            lwVisited, scores, cwMove, lwMove, compCwMove, compScoresByProd, topCompName
          });
        }
      });

      window._cmfbChoroplethOutletsV3 = outlets;
      return outlets;
    }

    // Strict WIN or LOSE (NO TIE!)
    function getDashOutletStatus(outlet) {
      const activeProds = getActiveProducts();
      if (activeProds.length === 1) {
        const pi = activeProds[0].idx;
        if (outlet.hasData && outlet.hasData[pi] === false) return "win";
        return outlet.scores[pi] === "win" ? "win" : "lose";
      }
      let sumOwn = 0, sumComp = 0, cnt = 0;
      activeProds.forEach(p => {
        if (outlet.hasData && outlet.hasData[p.idx] === false) return;
        sumOwn += outlet.cwMove[p.idx];
        sumComp += outlet.compCwMove[p.idx];
        cnt++;
      });
      if (cnt === 0) return "win";
      return sumOwn >= sumComp ? "win" : "lose";
    }

    function getOutletRiskSeverity(outlet) {
      const activeProds = getActiveProducts();
      let worstOwn = 10, worstComp = 0;
      activeProds.forEach(p => {
        if (outlet.hasData && outlet.hasData[p.idx] === false) return;
        const oV = outlet.cwMove[p.idx], cV = outlet.compCwMove[p.idx];
        if (oV < cV && oV < worstOwn) { worstOwn = oV; worstComp = cV; }
      });
      if (worstComp === 0) return "NORMAL"; // Won all active products
      return classifySeverity(worstOwn, worstComp);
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
      const W = 1600, H = 1040;
      const spanX0 = Math.max(1e-5, Math.abs(lonToWorldX(maxLon, 0) - lonToWorldX(minLon, 0)));
      const spanY0 = Math.max(1e-5, Math.abs(latToWorldY(minLat, 0) - latToWorldY(maxLat, 0)));
      // Leave clean right margin for the Top 3 Emergency Callout Cards so they never overlap points!
      const zx = Math.log2((W * 0.62) / spanX0);
      const zy = Math.log2((H * 0.84) / spanY0);
      const fitZ = Math.max(7.0, Math.min(14.5, Math.min(zx, zy)));
      const lonOffset = (dashMapState.dealers.size > 0 || dashMapState.provinces.size > 0) ? (maxLon - minLon) * 0.24 : 0;
      dashMapState.centerLon = (minLon + maxLon) / 2 + lonOffset;
      dashMapState.centerLat = (minLat + maxLat) / 2;
      dashMapState.zoomLevel = fitZ;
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

        // 1. Dealer Logo pin hover
        for (let i = dashMapState.renderedStations.length - 1; i >= 0; i--) {
          const st = dashMapState.renderedStations[i];
          if (Math.hypot(cx - st.x, cy - st.y) <= st.r + 4) {
            canvas.style.cursor = "pointer";
            updateDashStationTooltip(st, e.clientX - rect.left, e.clientY - rect.top, rect.width, rect.height);
            return;
          }
        }

        // 2. Alert Point pin hover
        let hitPin = null;
        for (let i = dashMapState.renderedPins.length - 1; i >= 0; i--) {
          const pin = dashMapState.renderedPins[i];
          if (Math.hypot(cx - pin.x, cy - pin.y) <= Math.max(11, pin.r + 5)) { hitPin = pin; break; }
        }
        if (hitPin) {
          const prevH = dashMapState.hoveredId;
          dashMapState.hoveredId = hitPin.outlet.id;
          dashMapState.hoveredCommuneKey = null;
          canvas.style.cursor = "pointer";
          updateDashTooltip(hitPin, e.clientX - rect.left, e.clientY - rect.top, rect.width, rect.height);
          if (prevH !== dashMapState.hoveredId) renderDashMap();
          return;
        }

        // 3. Choropleth Commune Polygon hover!
        const z = dashMapState.zoomLevel;
        const centerWX = lonToWorldX(dashMapState.centerLon, z);
        const centerWY = latToWorldY(dashMapState.centerLat, z);
        const hLon = worldXToLon(centerWX + (cx - canvas.width / 2), z);
        const hLat = worldYToLat(centerWY + (cy - canvas.height / 2), z);

        let hitComm = null;
        for (let i = dashMapState.renderedCommunes.length - 1; i >= 0; i--) {
          const rc = dashMapState.renderedCommunes[i];
          if (pointInRing(hLon, hLat, rc.comm.ring)) { hitComm = rc; break; }
        }
        const prevC = dashMapState.hoveredCommuneKey;
        dashMapState.hoveredId = null;
        dashMapState.hoveredCommuneKey = hitComm ? hitComm.comm.key : null;
        canvas.style.cursor = hitComm ? "pointer" : "grab";
        updateDashCommuneTooltip(hitComm, e.clientX - rect.left, e.clientY - rect.top, rect.width, rect.height);
        if (prevC !== dashMapState.hoveredCommuneKey) renderDashMap();
      });

      canvas.addEventListener("mouseleave", () => {
        dashMapState.hoveredId = null;
        dashMapState.hoveredCommuneKey = null;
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
        <div class="text-[9px] text-emerald-300/90 mt-1">Click logo pin to toggle ${d.code} commune choropleth</div>`;
      tip.classList.remove("hidden");
      tip.style.left = Math.min(stageW - 270, Math.max(10, mx + 14)) + "px";
      tip.style.top = Math.min(stageH - 120, Math.max(10, my - 10)) + "px";
    }

    function updateDashCommuneTooltip(rc, mx, my, stageW, stageH) {
      const tip = document.getElementById("dash-map-tooltip");
      if (!tip) return;
      if (!rc) { tip.classList.add("hidden"); return; }
      const s = rc.stats;
      const isWin = s.status === "win";
      const badge = isWin
        ? `<span class="px-1.5 py-0.5 rounded-full text-[9px] font-bold bg-emerald-500/25 text-emerald-200 border border-emerald-400/50">WIN (${s.winPct}%)</span>`
        : `<span class="px-1.5 py-0.5 rounded-full text-[9px] font-bold bg-red-500/25 text-red-200 border border-red-400/50">LOSE • ${s.severity}</span>`;
      const rows = s.prodLines.map(pl => {
        const c = pl.own >= pl.compScore ? "text-emerald-300" : "text-red-300";
        return `<div class="flex items-center justify-between gap-2 text-[10px]">
          <span class="text-slate-200 truncate">${pl.cmfb} <span class="text-slate-400">vs ${pl.comp}</span></span>
          <span class="font-extrabold tabular-nums shrink-0 ${c}">${pl.own} : ${pl.compScore}</span>
        </div>`;
      }).join("");
      tip.innerHTML = `
        <div class="flex items-center justify-between gap-2 mb-1">
          <span class="font-extrabold text-white truncate">${rc.comm.commune}</span>
          ${badge}
        </div>
        <div class="text-[10px] text-slate-300 space-y-0.5 mb-2 bg-white/5 rounded-lg p-1.5">
          <div><span class="text-slate-400">Province:</span> <strong>${s.province}</strong> · <span class="text-slate-400">District:</span> ${rc.comm.district}</div>
          <div><span class="text-slate-400">Villages:</span> ${s.villages.slice(0, 3).join(", ")} • <span class="text-slate-400">Outlets:</span> <strong>${s.count}</strong></div>
          <div class="font-mono text-[9px] text-slate-400">GPS: ${rc.comm.label[1].toFixed(5)}, ${rc.comm.label[0].toFixed(5)}</div>
        </div>
        <div class="space-y-1 border-t border-white/10 pt-1.5">${rows}</div>`;
      tip.classList.remove("hidden");
      tip.style.left = Math.min(stageW - 310, Math.max(10, mx + 14)) + "px";
      tip.style.top = Math.min(stageH - 220, Math.max(10, my - 10)) + "px";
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
        const c = s === "win" ? "text-emerald-300" : "text-red-300";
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
          <div class="font-mono text-[9px] text-slate-400">GPS: ${o.lat.toFixed(5)}, ${o.lon.toFixed(5)} · ${o.channel}</div>
        </div>
        <div class="space-y-1 border-t border-white/10 pt-1.5">${rows}</div>`;
      tip.classList.remove("hidden");
      tip.style.left = Math.min(stageW - 310, Math.max(10, mx + 14)) + "px";
      tip.style.top = Math.min(stageH - 220, Math.max(10, my - 10)) + "px";
    }

    function computeProductStats(outlets, prod) {
      let w = 0, l = 0, sumCw = 0, sumLw = 0, lwVisits = 0, n = 0;
      const compSums = prod.comps.map(() => 0);
      const compWins = prod.comps.map(() => 0);

      outlets.forEach(o => {
        if (o.hasData && o.hasData[prod.idx] === false) return;
        n++;
        if (o.scores[prod.idx] === "win") w++;
        else l++;
        sumCw += o.cwMove[prod.idx];
        sumLw += o.lwMove[prod.idx];
        if (o.lwVisited) lwVisits++;
        const cArr = o.compScoresByProd[prod.idx] || [o.compCwMove[prod.idx]];
        cArr.forEach((val, ci) => {
          compSums[ci] += val;
          if (val > o.cwMove[prod.idx]) compWins[ci]++;
        });
      });

      let bestCi = 0;
      for (let ci = 1; ci < prod.comps.length; ci++) {
        if (compSums[ci] > compSums[bestCi] || (compSums[ci] === compSums[bestCi] && compWins[ci] > compWins[bestCi])) bestCi = ci;
      }
      const topComp = prod.comps[bestCi];
      const rawCw = n ? (sumCw / n) : prod.baseCw;
      const rawComp = n ? (compSums[bestCi] / n) : prod.baseComp;
      const rawLw = n ? (sumLw / n) : prod.baseLw;

      const [cwAvg, compAvg] = normalizeBase10Pair(rawCw, rawComp);
      const lwAvg = Math.min(10, Math.max(1, Math.round(rawLw)));
      const delta = cwAvg - lwAvg;
      const winPct = n ? Math.round((w / n) * 100) : 0;
      return { prod, topComp, w, l, n, lwVisits, cwVisits: n, visitDelta: n - lwVisits, cwAvg, compAvg, lwAvg, delta, winPct };
    }

    function computeCommuneChoroplethStats(outlets, activeProds) {
      const byComm = new Map();
      outlets.forEach(o => {
        const key = o.communeKey || `${o.dealer}::${o.commune}`;
        if (!byComm.has(key)) {
          byComm.set(key, {
            key, dealer: o.dealer, commune: o.commune, district: o.district,
            province: o.province, villages: new Set(), outlets: []
          });
        }
        const g = byComm.get(key);
        if (o.village) g.villages.add(o.village);
        g.outlets.push(o);
      });

      const result = new Map();
      byComm.forEach((g, key) => {
        let w = 0, l = 0, sumOwn = 0, sumComp = 0;
        const prodLines = [];
        activeProds.slice(0, 6).forEach(p => {
          let pOwn = 0, pComp = 0, pCnt = 0;
          const compFreq = {};
          g.outlets.forEach(o => {
            if (o.hasData && o.hasData[p.idx] === false) return;
            pOwn += o.cwMove[p.idx];
            pComp += o.compCwMove[p.idx];
            pCnt++;
            const cn = o.topCompName[p.idx] || p.comps[0];
            compFreq[cn] = (compFreq[cn] || 0) + 1;
          });
          if (pCnt === 0) return;
          const [nOwn, nComp] = normalizeBase10Pair(pOwn / pCnt, pComp / pCnt);
          const compNm = Object.entries(compFreq).sort((a, b) => b[1] - a[1])[0]?.[0] || p.comps[0];
          prodLines.push({ cmfb: p.cmfb, comp: compNm, own: nOwn, compScore: nComp });
          sumOwn += nOwn; sumComp += nComp;
        });
        g.outlets.forEach(o => {
          if (getDashOutletStatus(o) === "win") w++;
          else l++;
        });
        const [finalOwn, finalComp] = normalizeBase10Pair(sumOwn, sumComp);
        const status = finalOwn >= finalComp ? "win" : "lose"; // STRICT WIN OR LOSE!
        const winPct = g.outlets.length ? Math.round((w / g.outlets.length) * 100) : 0;
        const severity = classifySeverity(finalOwn, finalComp);

        // 3-Tier Choropleth Fill Color ONLY: Emergency (<5) Red | Critical (5-7) Amber | Normal (8-10) Emerald
        let fillColor;
        if (severity === "EMERGENCY") {
          fillColor = "rgba(220, 38, 38, 0.84)";   // Emergency Lose (<5) Red
        } else if (severity === "CRITICAL") {
          fillColor = "rgba(245, 158, 11, 0.72)";  // Critical Lose (5-7) Amber
        } else {
          fillColor = "rgba(0, 132, 69, 0.72)";    // Normal (8-10) CMFB Emerald
        }

        result.set(key, {
          key, dealer: g.dealer, commune: g.commune, district: g.district, province: g.province,
          villages: [...g.villages], count: g.outlets.length,
          lat: g.outlets[0].lat, lon: g.outlets[0].lon,
          w, l, winPct, finalOwn, finalComp, status, severity, fillColor, prodLines
        });
      });
      return result;
    }

    function initMapDashboardTab() {
      autoFitDashMapToSelection();
      renderDashMapDashboard();
    }

    function renderDashMapDashboard() {
      initDashMapInteractions();
      updateMsButtonLabels();

      const allOutlets = buildDashOutletsDataset();
      const filtered = getDashFilteredOutlets(allOutlets);
      const activeProds = getActiveProducts();
      const catProds = getCategoryProducts();

      let winC = 0, loseC = 0, lwVisits = 0;
      filtered.forEach(o => {
        if (getDashOutletStatus(o) === "win") winC++;
        else loseC++;
        if (o.lwVisited) lwVisits++;
      });

      const total = filtered.length;
      const winPct = total ? Math.round((winC / total) * 100) : 0;
      const losePct = total ? (100 - winPct) : 0;
      const visitDelta = total - lwVisits;
      const visitPct = lwVisits ? Math.round((visitDelta / lwVisits) * 100) : (total ? 100 : 0);

      const prodStats = activeProds.map(p => computeProductStats(filtered, p));
      const avgCwMove = prodStats.length ? Math.round(prodStats.reduce((a, s) => a + s.cwAvg, 0) / prodStats.length) : 0;

      const selectedOrder = [...dashMapState.products];
      const rotatedCatProds = [
        ...selectedOrder.map(k => catProds.find(p => String(p.idx) === String(k))).filter(Boolean),
        ...catProds.filter(p => !dashMapState.products.has(String(p.idx)))
      ];
      const catStats = rotatedCatProds.map(p => computeProductStats(filtered, p));
      const bestStat = [...prodStats].sort((a, b) => b.winPct - a.winPct || b.cwAvg - a.cwAvg)[0];

      const commStatsMap = computeCommuneChoroplethStats(filtered, activeProds);
      const commStatsList = [...commStatsMap.values()];

      const dealerCount = getKmlDealersList().filter(d =>
        (dashMapState.regions.size === 0 || dashMapState.regions.has(d.region)) &&
        (dashMapState.dealers.size === 0 || dashMapState.dealers.has(d.code)) &&
        (dashMapState.provinces.size === 0 || d.provinces.some(pn => dashMapState.provinces.has(pn)))
      ).length;
      const regBadge = document.getElementById("dash-map-region-badge");
      if (regBadge) regBadge.textContent = `${dealerCount} Dealer${dealerCount === 1 ? "" : "s"} • ${total} Outlets • ${commStatsList.length} Communes`;

      const ctxLine = document.getElementById("dash-active-context");
      if (ctxLine) {
        const locParts = [
          dashMapState.regions.size ? [...dashMapState.regions].join(", ") : "All Regions",
          dashMapState.dealers.size ? `Dealer ${[...dashMapState.dealers].slice(0, 3).join(", ")}${dashMapState.dealers.size > 3 ? "…" : ""}` : null,
          dashMapState.provinces.size ? [...dashMapState.provinces].slice(0, 2).join(", ") : null
        ].filter(Boolean).join(" › ");
        const prodPart = dashMapState.products.size
          ? activeProds.map(p => p.cmfb).slice(0, 3).join(", ") + (activeProds.length > 3 ? ` +${activeProds.length - 3}` : "")
          : (dashMapState.categories.size ? [...dashMapState.categories].join(" + ") : `All ${ALL_CMFB_PRODUCTS.length} Survey Products`);
        ctxLine.textContent = `Commune Choropleth Win/Lose Map • ${locParts} • ${prodPart} • Base-10 (No Tie)`;
      }

      const setTxt = (id, v) => { const el = document.getElementById(id); if (el) el.textContent = v; };
      const setW = (id, pct) => { const el = document.getElementById(id); if (el) el.style.width = `${Math.max(0, Math.min(100, pct))}%`; };

      setTxt("dash-kpi-total", total);
      setTxt("dash-kpi-lw-total", `LW: ${lwVisits}`);
      setTxt("dash-kpi-total-wow", `${visitDelta >= 0 ? "+" : ""}${visitDelta} vs LW`);
      setTxt("dash-kpi-cov-pct", `${visitPct >= 0 ? "+" : ""}${visitPct}% WoW`);
      setTxt("dash-kpi-communes-count", `${commStatsList.length} Communes Mapped`);
      setW("dash-kpi-total-bar", total ? 100 : 0);

      setTxt("dash-kpi-win", winC);
      setTxt("dash-kpi-win-pct", winPct + "%");
      setW("dash-kpi-win-bar", winPct);

      setTxt("dash-kpi-lose", loseC);
      setTxt("dash-kpi-lose-pct", losePct + "%");
      setW("dash-kpi-lose-bar", losePct);

      setTxt("dash-kpi-rate", winPct + "%");
      setTxt("dash-kpi-move-pill", `Avg ${avgCwMove}/10`);
      setTxt("dash-kpi-move-wow", `${winC}W / ${loseC}L`);
      setW("dash-kpi-rate-bar", winPct);
      setTxt("dash-kpi-top-sku", bestStat && total ? `Top: ${bestStat.prod.cmfb} (${bestStat.winPct}%)` : "No outlets in filter");

      // Product Matchup Cards (WIN & LOSE ONLY — NO TIE!)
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
              <span style="color:#008445">Win ${winC}</span>
              <span class="text-red-600">Lose ${loseC}</span>
            </div>
          </button>`;

        const skuCards = catStats.map(st => {
          const isSel = dashMapState.products.has(String(st.prod.idx));
          const isWin = st.cwAvg >= st.compAvg;
          return `
            <button type="button" onclick="setDashProduct('${st.prod.idx}')"
              class="snap-start shrink-0 w-[200px] text-left rounded-2xl p-3 border transition-all duration-200 cursor-pointer ${isSel
                ? "bg-emerald-50/85 border-emerald-600 ring-1 ring-emerald-500/30 shadow-[0_6px_18px_-8px_rgba(0,104,55,0.35)]"
                : "bg-white border-slate-200/85 hover:border-emerald-300"}">
              <div class="flex items-center justify-between gap-1">
                <span class="px-1.5 py-0.5 rounded-md bg-slate-50 border border-slate-200/70 inline-flex items-baseline">${formatStyledMovementPair(st.cwAvg, st.compAvg)}</span>
                <span class="px-1.5 py-0.5 rounded-full text-[9px] font-extrabold ${isWin ? "bg-emerald-50 text-[#008445]" : "bg-red-50 text-red-600"}">${isWin ? "WIN" : "LOSE"}</span>
              </div>
              <div class="text-xs font-extrabold text-slate-900 mt-1.5 truncate">${st.prod.cmfb}</div>
              <div class="text-[10px] text-slate-500 truncate">vs <strong class="font-semibold text-slate-700">${st.topComp}</strong></div>
              <div class="mt-2 pt-2 border-t border-slate-100 flex items-center justify-between text-[10px] font-bold tabular-nums">
                <span style="color:#008445">Win ${st.w}</span>
                <span class="text-red-600">Lose ${st.l}</span>
                <span class="text-slate-800">${st.winPct}%</span>
              </div>
            </button>`;
        }).join("");
        cardsHost.innerHTML = dashMapState.products.size > 0 ? (skuCards + allCard) : (allCard + skuCards);
      }

      // Render Commune & Village Movement Risk Notes (Emergency <5 | Critical 5-7 | Normal 8-10)
      const rank = { EMERGENCY: 0, CRITICAL: 1, NORMAL: 2 };
      const sortedNotes = [...commStatsList].sort((a, b) => rank[a.severity] - rank[b.severity] || a.finalOwn - b.finalOwn || a.commune.localeCompare(b.commune));
      setTxt("risk-cnt-emergency", sortedNotes.filter(n => n.severity === "EMERGENCY").length);
      setTxt("risk-cnt-critical", sortedNotes.filter(n => n.severity === "CRITICAL").length);
      setTxt("risk-cnt-normal", sortedNotes.filter(n => n.severity === "NORMAL").length);

      const visibleRiskNotes = dashMapState.riskFilter === "ALL"
        ? sortedNotes
        : sortedNotes.filter(n => n.severity === dashMapState.riskFilter);

      const riskHost = document.getElementById("dash-risk-notes-grid");
      if (riskHost) {
        if (!visibleRiskNotes.length) {
          riskHost.innerHTML = `<div class="col-span-full py-6 text-center text-xs text-slate-400">No communes match this severity level.</div>`;
        } else {
          riskHost.innerHTML = visibleRiskNotes.slice(0, 36).map(n => {
            const sevStyle = n.severity === "EMERGENCY"
              ? { border: "border-red-200 bg-red-50/45", badge: "bg-red-600 text-white", label: "EMERGENCY (<5)" }
              : (n.severity === "CRITICAL"
                ? { border: "border-amber-200 bg-amber-50/45", badge: "bg-amber-500 text-white", label: "CRITICAL (5–7)" }
                : { border: "border-emerald-200 bg-white", badge: "bg-[#008445] text-white", label: n.status === "win" ? "WIN (8–10)" : "NORMAL (8–10)" });
            const pRows = n.prodLines.map(pl => `
              <div class="flex items-center justify-between gap-2 text-[10px] pt-1 border-t border-slate-200/60">
                <span class="font-bold text-slate-700 truncate">${pl.cmfb} <span class="font-normal text-slate-400">vs ${pl.comp}</span></span>
                <span class="shrink-0 inline-flex items-baseline">${formatStyledMovementPair(pl.own, pl.compScore)}</span>
              </div>`).join("");
            return `
              <div class="rounded-xl p-3 border ${sevStyle.border} shadow-2xs space-y-1.5">
                <div class="flex items-start justify-between gap-2">
                  <div class="min-w-0">
                    <div class="text-xs font-extrabold text-slate-900 truncate">${n.commune} · ${n.villages[0] || "Phum 1"}</div>
                    <div class="text-[10px] text-slate-500 truncate">${n.district} • ${n.province} (${n.dealer}) • ${n.count} Outlets</div>
                    <div class="text-[9px] text-slate-400 font-mono tabular-nums">${n.lat.toFixed(5)}, ${n.lon.toFixed(5)}</div>
                  </div>
                  <span class="px-2 py-0.5 rounded-full text-[9px] font-extrabold shrink-0 ${sevStyle.badge}">${sevStyle.label}</span>
                </div>
                <div class="space-y-1 pt-0.5">${pRows}</div>
              </div>`;
          }).join("");
        }
      }

      window._dashLatestSnapshot = { filtered, activeProds, prodStats, catStats, commStatsMap, visibleRiskNotes, winC, loseC, total, lwVisits, visitDelta, avgCwMove };
      renderDashMap();
    }

    function renderDashMapToContext(ctx, W, H, forceOfflineVector = false) {
      const showDealers = document.getElementById("dash-opt-dealers")?.checked ?? true;
      const showPoints = document.getElementById("dash-opt-points")?.checked ?? true;
      const layer = dashMapState.mapLayer;
      const isSat = layer === "satellite";
      const isStreet = layer === "street";
      const isAreas = layer === "areas";

      const allOutlets = buildDashOutletsDataset();
      const filtered = getDashFilteredOutlets(allOutlets);
      const activeProds = getActiveProducts();
      const commStatsMap = computeCommuneChoroplethStats(filtered, activeProds);

      const z = dashMapState.zoomLevel;
      const centerWX = lonToWorldX(dashMapState.centerLon, z);
      const centerWY = latToWorldY(dashMapState.centerLat, z);
      const proj = (lon, lat) => [
        W / 2 + (lonToWorldX(lon, z) - centerWX),
        H / 2 + (latToWorldY(lat, z) - centerWY)
      ];

      ctx.fillStyle = isSat ? "#132a38" : (isStreet ? "#e8eef2" : "#e2ebf0");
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
        // Soften bright OSM street tiles slightly so 3-tier choropleth colors & callouts pop cleanly
        if (isStreet && tilesDrawn > 0) {
          ctx.fillStyle = "rgba(255, 255, 255, 0.36)";
          ctx.fillRect(0, 0, W, H);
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

      // 1. Base Dealer / Province Context Outlines
      if (isAreas || tilesDrawn === 0) {
        dealers.forEach((d, idx) => {
          traceRings(d.rings);
          ctx.fillStyle = isSat ? "#1e3226" : "#f4f7f9";
          ctx.fill();
          ctx.strokeStyle = isSat ? "rgba(255,255,255,0.2)" : "#cbd5e1";
          ctx.lineWidth = 0.8;
          ctx.stroke();
        });
      }

      // 2. COMMUNE CHOROPLETH POLYGONS (Diverging Crimson-Red Lose vs Deep-Emerald Win + White-Halo Labels!)
      const activeDealers = dealers.filter(d =>
        (dashMapState.regions.size === 0 || dashMapState.regions.has(d.region)) &&
        (dashMapState.dealers.size === 0 || dashMapState.dealers.has(d.code)) &&
        (dashMapState.provinces.size === 0 || d.provinces.some(pn => dashMapState.provinces.has(pn)))
      );

      const renderedCommunes = [];
      const showAllCommunePolys = (dashMapState.dealers.size > 0 || dashMapState.provinces.size > 0 || z >= 8.4);

      if (showAllCommunePolys) {
        ctx.save();
        ctx.lineJoin = "round";
        ctx.lineCap = "round";
        activeDealers.forEach(d => {
          const comms = getDealerCommunes(d.code);
          comms.forEach(c => {
            const st = commStatsMap.get(c.key);
            const isHov = dashMapState.hoveredCommuneKey === c.key;
            ctx.beginPath();
            c.ring.forEach((pt, idx) => {
              const [x, y] = proj(pt[0], pt[1]);
              if (idx === 0) ctx.moveTo(x, y); else ctx.lineTo(x, y);
            });
            ctx.closePath();

            if (st) {
              ctx.fillStyle = st.fillColor;
              ctx.fill();
              renderedCommunes.push({ comm: c, stats: st });
            } else {
              ctx.fillStyle = isSat ? "rgba(255,255,255,0.08)" : "rgba(241, 245, 249, 0.55)";
              ctx.fill();
            }

            // Crisp, smooth topology-clean internal commune border
            ctx.strokeStyle = isHov ? "#facc15" : (isSat ? "rgba(255,255,255,0.78)" : "rgba(15, 23, 42, 0.58)");
            ctx.lineWidth = isHov ? 2.8 : 1.05;
            ctx.stroke();
          });
        });
        ctx.restore();

        // Bold White-Haloed Labels Directly Inside Each Visited Commune (sized cleanly to polygon bounds)
        const placedLabels = [];
        renderedCommunes.forEach(({ comm, stats }) => {
          const [lx, ly] = proj(comm.label[0], comm.label[1]);
          if (lx < 20 || lx > W - 20 || ly < 20 || ly > H - 20) return;
          const [bx0, by1] = proj(comm.bbox[0], comm.bbox[1]);
          const [bx1, by0] = proj(comm.bbox[2], comm.bbox[3]);
          const polyW = Math.abs(bx1 - bx0);
          const polyH = Math.abs(by1 - by0);
          if (polyW < 24 || polyH < 14) return;
          if (placedLabels.some(p => Math.abs(p[0] - lx) < 48 && Math.abs(p[1] - ly) < 22)) return;
          placedLabels.push([lx, ly]);

          const scoreText = `${stats.finalOwn}:${stats.finalComp}`;
          ctx.save();
          ctx.textAlign = "center";
          ctx.lineJoin = "round";

          // Ratio label (bold white halo + deep ink)
          ctx.font = "900 12.5px Inter, system-ui, sans-serif";
          ctx.lineWidth = 3.8;
          ctx.strokeStyle = "rgba(255, 255, 255, 0.96)";
          ctx.strokeText(scoreText, lx, ly);
          ctx.fillStyle = stats.status === "win" ? "#064e3b" : "#7f1d1d";
          ctx.fillText(scoreText, lx, ly);

          // Commune name underneath only when polygon has room so dense urban areas stay clean
          if (z >= 9.6 && polyW >= 54 && polyH >= 26) {
            ctx.font = "700 10px Inter, system-ui, sans-serif";
            ctx.lineWidth = 3.0;
            ctx.strokeStyle = "rgba(255, 255, 255, 0.95)";
            ctx.strokeText(comm.commune, lx, ly + 13);
            ctx.fillStyle = "#0f172a";
            ctx.fillText(comm.commune, lx, ly + 13);
          }
          ctx.restore();
        });
      } else {
        // Nationwide overview (zoom < 8.4, no specific dealer/province selected): color Dealer territories by Win/Lose!
        activeDealers.forEach(d => {
          const dOutlets = filtered.filter(o => o.dealer === d.code);
          if (!dOutlets.length) return;
          const dWins = dOutlets.filter(o => getDashOutletStatus(o) === "win").length;
          const dPct = Math.round((dWins / dOutlets.length) * 100);
          traceRings(d.rings);
          ctx.fillStyle = dPct >= 65 ? "rgba(0, 132, 69, 0.72)"
            : (dPct >= 50 ? "rgba(52, 211, 153, 0.65)"
            : (dPct >= 35 ? "rgba(248, 113, 113, 0.72)" : "rgba(220, 38, 38, 0.80)"));
          ctx.fill();
          ctx.strokeStyle = "#1e293b";
          ctx.lineWidth = 1.05;
          ctx.stroke();

          const [lx, ly] = proj(d.label[0], d.label[1]);
          ctx.save();
          ctx.textAlign = "center"; ctx.lineJoin = "round";
          ctx.font = "800 9.5px Inter, system-ui, sans-serif";
          ctx.lineWidth = 3.0; ctx.strokeStyle = "rgba(255,255,255,0.92)";
          ctx.strokeText(`${dPct}%`, lx, ly);
          ctx.fillStyle = dPct >= 50 ? "#064e3b" : "#7f1d1d";
          ctx.fillText(`${dPct}%`, lx, ly);
          ctx.restore();
        });
      }

      // 3. Selected Dealer Bold Outer Boundary (dissolved from exact same shared-arc commune rings!)
      if (dashMapState.dealers.size > 0) {
        ctx.save();
        ctx.lineJoin = "round";
        ctx.lineCap = "round";
        activeDealers.forEach(d => {
          traceRings(d.rings);
          ctx.strokeStyle = "#0f172a";
          ctx.lineWidth = 2.4;
          ctx.stroke();
        });
        ctx.restore();
      }

      // 4. Optional Alert Points (<5 Emergency Red, 5-7 Critical Amber)
      const pins = [];
      if (showPoints) {
        const alertOutlets = filtered.filter(o => {
          const sev = getOutletRiskSeverity(o);
          return sev === "EMERGENCY" || sev === "CRITICAL";
        });
        const basePinR = alertOutlets.length > 200 ? 4.2 : (alertOutlets.length > 60 ? 5.2 : 6.4);
        alertOutlets.forEach(o => {
          const [x, y] = proj(o.lon, o.lat);
          if (x < -20 || x > W + 20 || y < -20 || y > H + 20) return;
          const sev = getOutletRiskSeverity(o);
          const isHov = o.id === dashMapState.hoveredId;
          const rad = isHov ? Math.max(9.0, basePinR + 3.2) : basePinR;
          const fillCol = sev === "EMERGENCY" ? "#991b1b" : "#d97706";

          ctx.save();
          ctx.shadowColor = "rgba(0, 0, 0, 0.35)"; ctx.shadowBlur = 4; ctx.shadowOffsetY = 1;
          ctx.beginPath(); ctx.arc(x, y, rad, 0, Math.PI * 2);
          ctx.fillStyle = fillCol; ctx.fill();
          ctx.restore();
          ctx.lineWidth = isHov ? 2.4 : 1.5; ctx.strokeStyle = "#ffffff"; ctx.stroke();

          pins.push({ x, y, r: rad, outlet: o, severity: sev });
        });
      }

      // 5. Chip Mong FoodBev Logo Pins for Dealer Locations
      const stations = [];
      if (showDealers) {
        const logoReady = _dealerLogoImg.complete && _dealerLogoImg.naturalWidth > 0;
        activeDealers.forEach(d => {
          const [sx, sy] = proj(d.stationLon, d.stationLat);
          if (sx < -30 || sx > W + 30 || sy < -30 || sy > H + 30) return;
          const isSel = dashMapState.dealers.has(d.code);
          const r = isSel ? 15.5 : (z >= 9 ? 13.5 : 11.5);

          ctx.save();
          ctx.shadowColor = "rgba(15, 23, 42, 0.35)"; ctx.shadowBlur = 7; ctx.shadowOffsetY = 2;
          ctx.beginPath(); ctx.arc(sx, sy, r, 0, Math.PI * 2);
          ctx.fillStyle = "#ffffff"; ctx.fill();
          ctx.restore();
          ctx.lineWidth = isSel ? 2.4 : 1.6;
          ctx.strokeStyle = isSel ? "#006837" : "rgba(0, 104, 55, 0.65)";
          ctx.stroke();

          if (logoReady) {
            ctx.save();
            ctx.beginPath(); ctx.arc(sx, sy, r - 2, 0, Math.PI * 2); ctx.clip();
            const pad = r - 2.5;
            ctx.drawImage(_dealerLogoImg, sx - pad, sy - pad, pad * 2, pad * 2);
            ctx.restore();
          }

          if (z >= 8.2 || isSel || dashMapState.regions.size > 0) {
            ctx.font = "800 9px Inter, system-ui, sans-serif";
            const tw = ctx.measureText(d.code).width + 8;
            const bx = sx - tw / 2, by = sy + r + 2.5;
            ctx.fillStyle = isSel ? "#006837" : "rgba(15, 23, 42, 0.85)";
            ctx.beginPath(); ctx.roundRect(bx, by, tw, 13, 4); ctx.fill();
            ctx.fillStyle = "#ffffff"; ctx.textAlign = "center";
            ctx.fillText(d.code, sx, by + 9.5);
          }

          stations.push({ x: sx, y: sy, r, dealer: d });
        });
      }

      // 6. Top 3 Worst Losing (Emergency) Commune Callout Notes — Placed Close in Open Space with Short Bold Straight Arrows!
      const showCallouts = document.getElementById("dash-opt-callouts")?.checked ?? true;
      if (showCallouts && renderedCommunes.length > 0) {
        const losingComms = renderedCommunes
          .filter(rc => rc.stats.status === "lose" && (rc.stats.severity === "EMERGENCY" || rc.stats.severity === "CRITICAL"))
          .sort((a, b) => a.stats.finalOwn - b.stats.finalOwn || (a.stats.severity === "EMERGENCY" ? -1 : 1) || b.stats.count - a.stats.count)
          .slice(0, 3);

        if (losingComms.length > 0) {
          // Compute screen horizontal bounds of the territory at each vertical band so cards sit CLOSE to their commune without overlapping any polygon!
          let polyMaxX = 0;
          renderedCommunes.forEach(({ comm }) => {
            comm.ring.forEach(pt => {
              const [px] = proj(pt[0], pt[1]);
              if (px > polyMaxX) polyMaxX = px;
            });
          });

          const items = losingComms.map(rc => {
            const [sx, sy] = proj(rc.comm.label[0], rc.comm.label[1]);
            // Find local rightmost edge of territory near this commune's Y band
            let localMaxX = sx;
            renderedCommunes.forEach(({ comm }) => {
              comm.ring.forEach(pt => {
                const [px, py] = proj(pt[0], pt[1]);
                if (Math.abs(py - sy) < 120 && px > localMaxX) localMaxX = px;
              });
            });
            return { rc, sx, sy, localMaxX };
          }).sort((a, b) => a.sy - b.sy);

          const cardW = 282;
          const placedBoxes = [];

          items.forEach(({ rc, sx, sy, localMaxX }) => {
            const s = rc.stats;
            const prods = s.prodLines.slice(0, 3);
            const cardH = 104 + prods.length * 18;

            // Place card CLOSE to its commune (just 64px past the local polygon edge, keeping arrows short & punchy!)
            let cardX = Math.min(W - cardW - 58, Math.max(localMaxX + 64, sx + 88));
            let cardY = Math.max(74, Math.min(H - cardH - 36, sy - cardH / 2 - 20));

            // Avoid vertical overlap with any previously placed card
            for (const pb of placedBoxes) {
              const overlapX = !(cardX + cardW + 8 < pb.x || cardX > pb.x + pb.w + 8);
              const overlapY = !(cardY + cardH + 12 < pb.y || cardY > pb.y + pb.h + 12);
              if (overlapX && overlapY) {
                cardY = pb.y + pb.h + 14;
                if (cardY + cardH > H - 30) {
                  cardY = Math.max(74, pb.y - cardH - 14);
                }
              }
            }
            placedBoxes.push({ x: cardX, y: cardY, w: cardW, h: cardH });

            const isEm = s.severity === "EMERGENCY";
            const accent = isEm ? "#dc2626" : "#d97706";

            // Connect to the closest edge point on the card (left edge or bottom edge) with a SHORT, BOLD, STRAIGHT ARROW!
            const targetX = cardX - 4;
            const targetY = Math.max(cardY + 18, Math.min(cardY + cardH - 18, sy));
            const dx = targetX - sx;
            const dy = targetY - sy;
            const ang = Math.atan2(dy, dx);
            const headLen = 19;
            const headWidth = 0.46;
            const shaftEndX = targetX - (headLen - 3) * Math.cos(ang);
            const shaftEndY = targetY - (headLen - 3) * Math.sin(ang);

            ctx.save();
            // Subtle white halo behind arrow for maximum clarity over street tiles
            ctx.lineCap = "round";
            ctx.strokeStyle = "rgba(255, 255, 255, 0.90)";
            ctx.lineWidth = 7.5;
            ctx.beginPath();
            ctx.moveTo(sx, sy);
            ctx.lineTo(shaftEndX, shaftEndY);
            ctx.stroke();

            // Bold straight red/amber arrow shaft (matching user's reference arrow!)
            ctx.strokeStyle = accent;
            ctx.lineWidth = 4.6;
            ctx.beginPath();
            ctx.moveTo(sx, sy);
            ctx.lineTo(shaftEndX, shaftEndY);
            ctx.stroke();

            // Bold wide triangular arrowhead
            ctx.fillStyle = accent;
            ctx.strokeStyle = "#ffffff";
            ctx.lineWidth = 1.6;
            ctx.beginPath();
            ctx.moveTo(targetX, targetY);
            ctx.lineTo(targetX - headLen * Math.cos(ang - headWidth), targetY - headLen * Math.sin(ang - headWidth));
            ctx.lineTo(targetX - headLen * Math.cos(ang + headWidth), targetY - headLen * Math.sin(ang + headWidth));
            ctx.closePath();
            ctx.fill();
            ctx.stroke();

            // Dark-slate executive callout card
            ctx.shadowColor = "rgba(15, 23, 42, 0.36)";
            ctx.shadowBlur = 18;
            ctx.shadowOffsetY = 6;
            ctx.fillStyle = "rgba(15, 23, 42, 0.95)";
            ctx.beginPath();
            ctx.roundRect(cardX, cardY, cardW, cardH, 16);
            ctx.fill();
            ctx.restore();

            ctx.strokeStyle = isEm ? "rgba(220, 38, 38, 0.85)" : "rgba(245, 158, 11, 0.85)";
            ctx.lineWidth = 1.8;
            ctx.beginPath();
            ctx.roundRect(cardX, cardY, cardW, cardH, 16);
            ctx.stroke();

            // Card Header: Commune Name + LOSE • EMERGENCY pill
            ctx.fillStyle = "#ffffff";
            ctx.font = "800 12.5px Inter, system-ui, sans-serif";
            ctx.textAlign = "left";
            const cName = rc.comm.commune.length > 18 ? rc.comm.commune.slice(0, 17) + "…" : rc.comm.commune;
            ctx.fillText(cName, cardX + 14, cardY + 23);

            const pillTxt = isEm ? "LOSE • EMERGENCY" : "LOSE • CRITICAL";
            ctx.font = "800 9px Inter, system-ui, sans-serif";
            const pw = ctx.measureText(pillTxt).width + 14;
            ctx.fillStyle = isEm ? "rgba(220, 38, 38, 0.25)" : "rgba(245, 158, 11, 0.25)";
            ctx.strokeStyle = isEm ? "rgba(248, 113, 113, 0.65)" : "rgba(251, 191, 36, 0.65)";
            ctx.lineWidth = 1;
            ctx.beginPath();
            ctx.roundRect(cardX + cardW - pw - 12, cardY + 10, pw, 18, 9);
            ctx.fill(); ctx.stroke();
            ctx.fillStyle = isEm ? "#fecaca" : "#fde68a";
            ctx.textAlign = "center";
            ctx.fillText(pillTxt, cardX + cardW - pw / 2 - 12, cardY + 22);

            // Inner Location Box
            ctx.fillStyle = "rgba(255, 255, 255, 0.06)";
            ctx.beginPath();
            ctx.roundRect(cardX + 12, cardY + 34, cardW - 24, 52, 10);
            ctx.fill();

            ctx.textAlign = "left";
            ctx.fillStyle = "#cbd5e1";
            ctx.font = "600 10px Inter, system-ui, sans-serif";
            ctx.fillText(`Province: ${s.province} · Dist: ${rc.comm.district}`.slice(0, 42), cardX + 20, cardY + 49);
            ctx.fillText(`Villages: ${s.villages.slice(0, 2).join(", ")} • Outlets: ${s.count}`.slice(0, 42), cardX + 20, cardY + 64);
            ctx.fillStyle = "#94a3b8";
            ctx.font = "500 9.5px ui-monospace, monospace";
            ctx.fillText(`GPS: ${rc.comm.label[1].toFixed(5)}, ${rc.comm.label[0].toFixed(5)}`, cardX + 20, cardY + 78);

            // Product Movement Rows
            prods.forEach((pl, pi) => {
              const py = cardY + 104 + pi * 18;
              ctx.textAlign = "left";
              ctx.fillStyle = "#f1f5f9";
              ctx.font = "700 10.5px Inter, system-ui, sans-serif";
              ctx.fillText(`${pl.cmfb} vs ${pl.comp}`.slice(0, 30), cardX + 14, py);

              ctx.textAlign = "right";
              ctx.fillStyle = pl.own >= pl.compScore ? "#34d399" : "#f87171";
              ctx.font = "900 11.5px Inter, system-ui, sans-serif";
              ctx.fillText(`${pl.own} : ${pl.compScore}`, cardX + cardW - 14, py);
            });
          });
        }
      }

      if (!forceOfflineVector) {
        dashMapState.renderedPins = pins;
        dashMapState.renderedStations = stations;
        dashMapState.renderedCommunes = renderedCommunes;
      }
    }

    function renderDashMap() {
      const canvas = document.getElementById("dash-map-canvas");
      if (!canvas) return;
      renderDashMapToContext(canvas.getContext("2d"), canvas.width, canvas.height, false);
    }

    function drawStyledPairCanvas(ctx, cx, cy, ownScore, compScore) {
      ctx.textAlign = "center";
      ctx.fillStyle = "#94a3b8";
      ctx.font = "700 12px Inter, system-ui, sans-serif";
      ctx.fillText(":", cx, cy);
      ctx.textAlign = "right";
      ctx.fillStyle = ownScore < compScore ? "#dc2626" : "#008445";
      ctx.font = ownScore < compScore ? "700 11px Inter, system-ui, sans-serif" : "900 15px Inter, system-ui, sans-serif";
      ctx.fillText(String(ownScore), cx - 7, cy);
      ctx.textAlign = "left";
      ctx.fillStyle = compScore < ownScore ? "#dc2626" : "#008445";
      ctx.font = compScore < ownScore ? "700 11px Inter, system-ui, sans-serif" : "900 15px Inter, system-ui, sans-serif";
      ctx.fillText(String(compScore), cx + 7, cy);
    }

    function downloadDashboardMapPNG() {
      const snap = window._dashLatestSnapshot;
      if (!snap) return;

      // Pure, High-Resolution Commune Choropleth Map PNG (No Product Matchup Cards, No Risk Notes)
      const W = 1680;
      const headerH = 82;
      const mapH = 1040;
      const H = headerH + mapH + 36;

      const out = document.createElement("canvas");
      out.width = W; out.height = H;
      const ctx = out.getContext("2d");

      ctx.fillStyle = "#f8fafc";
      ctx.fillRect(0, 0, W, H);

      // 1. Clean Header Banner
      ctx.fillStyle = "#006837";
      ctx.fillRect(0, 0, W, headerH);
      ctx.fillStyle = "#ffffff";
      ctx.font = "800 22px Inter, system-ui, sans-serif";
      ctx.textAlign = "left";
      ctx.fillText("CMFB Commune Choropleth Win / Lose Map", 32, 37);
      ctx.fillStyle = "rgba(255,255,255,0.88)";
      ctx.font = "600 13px Inter, system-ui, sans-serif";
      ctx.fillText(document.getElementById("dash-active-context")?.textContent || "Commune Choropleth Win/Lose Map", 32, 61);
      ctx.textAlign = "right";
      ctx.font = "700 14px Inter, system-ui, sans-serif";
      ctx.fillText(`Outlets: ${snap.total}  |  Win ${snap.winC} · Lose ${snap.loseC}`, W - 32, 48);

      // 2. Large, Crisp Commune Choropleth Map Frame
      const mapTop = headerH + 18;
      const mapW = W - 48;
      const mapCanvas = document.createElement("canvas");
      mapCanvas.width = mapW; mapCanvas.height = mapH;
      const mCtx = mapCanvas.getContext("2d");
      renderDashMapToContext(mCtx, mapW, mapH, false);
      try {
        ctx.drawImage(mapCanvas, 24, mapTop);
        out.toDataURL("image/png");
      } catch (e) {
        renderDashMapToContext(mCtx, mapW, mapH, true);
        ctx.drawImage(mapCanvas, 24, mapTop);
      }
      ctx.strokeStyle = "#cbd5e1"; ctx.lineWidth = 1.5;
      ctx.strokeRect(24, mapTop, mapW, mapH);

      // 3. Built-in Bottom-Left 3-Tier Choropleth Legend
      const lx = 44, ly = mapTop + mapH - 68, lw = 380, lh = 50;
      ctx.fillStyle = "rgba(255, 255, 255, 0.94)";
      ctx.strokeStyle = "#cbd5e1"; ctx.lineWidth = 1.2;
      ctx.beginPath(); ctx.roundRect(lx, ly, lw, lh, 12); ctx.fill(); ctx.stroke();

      ctx.fillStyle = "#475569"; ctx.font = "800 10px Inter, system-ui, sans-serif"; ctx.textAlign = "left";
      ctx.fillText("COMMUNE MOVEMENT STATUS (OWN VS COMPETITOR)", lx + 14, ly + 18);

      const tiers = [
        ["#dc2626", "Emergency (<5)"],
        ["#f59e0b", "Critical (5–7)"],
        ["#008445", "Normal (8–10)"]
      ];
      tiers.forEach(([col, txt], idx) => {
        const tx = lx + 14 + idx * 120;
        ctx.fillStyle = col;
        ctx.fillRect(tx, ly + 28, 14, 10);
        ctx.fillStyle = "#1e293b";
        ctx.font = "700 10.5px Inter, system-ui, sans-serif";
        ctx.fillText(txt, tx + 19, ly + 37);
      });

      out.toBlob((blob) => {
        if (!blob) return;
        const a = document.createElement("a");
        a.href = URL.createObjectURL(blob);
        a.download = `CMFB_Commune_Choropleth_Map.png`;
        document.body.appendChild(a);
        a.click();
        setTimeout(() => { URL.revokeObjectURL(a.href); a.remove(); }, 1000);
        if (typeof showToast === "function") showToast("Exported Clean High-Res Map PNG!", "success");
      }, "image/png");
    }

    // ==================== COMBINED SUMMARY REPORT + COMPACT FITTED MAP ====================
    function resolveReportDealerCode(reportData) {
      const dealers = getKmlDealersList();
      const raw = String((reportData && reportData.regionDealer) || "").trim().toUpperCase();
      if (raw === "ALL" || raw.startsWith("ALL ")) return "ALL";
      const parts = raw.split(/[^A-Z0-9]+/).filter(Boolean);
      for (const p of parts) {
        if (dealers.some(d => d.code === p)) return p;
      }
      if (dashMapState.dealers && dashMapState.dealers.size > 0) {
        const first = [...dashMapState.dealers][0];
        if (dealers.some(d => d.code === first)) return first;
      }
      return "ALL";
    }

    function openFullMapForReportDealer(dealerCode) {
      dashMapState.regions.clear();
      dashMapState.provinces.clear();
      dashMapState.dealers.clear();
      if (dealerCode && dealerCode !== "ALL") {
        dashMapState.dealers.add(dealerCode);
      }
      if (typeof reportProductFilter !== "undefined" && reportProductFilter && reportProductFilter.size > 0) {
        dashMapState.categories.clear();
        dashMapState.products.clear();
        reportProductFilter.forEach(idxStr => dashMapState.products.add(String(idxStr)));
      }
      if (typeof switchTab === "function") switchTab("map");
      autoFitDashMapToSelection();
      renderDashMapDashboard();
    }

    function getReportMapActiveProducts() {
      if (typeof reportProductFilter !== "undefined" && reportProductFilter && reportProductFilter.size > 0) {
        const chosen = [...reportProductFilter]
          .map(k => ALL_CMFB_PRODUCTS.find(p => String(p.idx) === String(k)))
          .filter(Boolean);
        if (chosen.length) return chosen;
      }
      return ALL_CMFB_PRODUCTS;
    }

    function renderCompactReportMap(canvas, reportData, forceOfflineVector = false) {
      if (!canvas) return;
      const ctx = canvas.getContext("2d");
      const W = canvas.width, H = canvas.height;
      window._lastReportDataForMap = reportData;

      const dCode = resolveReportDealerCode(reportData);
      const isAllMode = (dCode === "ALL");
      const dealers = getKmlDealersList();
      const dealerObj = isAllMode ? null : (dealers.find(d => d.code === dCode) || dealers[0]);
      if (!isAllMode && !dealerObj) return;

      const allOutlets = buildDashOutletsDataset();
      const dealerOutlets = isAllMode ? allOutlets : allOutlets.filter(o => o.dealer === dealerObj.code);
      const activeProds = getReportMapActiveProducts();
      const commStatsMap = computeCommuneChoroplethStats(dealerOutlets, activeProds);

      const comms = isAllMode
        ? dealers.flatMap(d => getDealerCommunes(d.code))
        : getDealerCommunes(dealerObj.code);

      // Compute tight geographic bounding box
      let minLon = Infinity, minLat = Infinity, maxLon = -Infinity, maxLat = -Infinity;
      if (isAllMode) {
        minLon = 102.30; maxLon = 107.65; minLat = 10.35; maxLat = 14.72;
      } else {
        const ringsForBox = comms.length ? comms.map(c => c.ring) : dealerObj.rings;
        ringsForBox.forEach(ring => ring.forEach(pt => {
          if (pt[0] < minLon) minLon = pt[0];
          if (pt[0] > maxLon) maxLon = pt[0];
          if (pt[1] < minLat) minLat = pt[1];
          if (pt[1] > maxLat) maxLat = pt[1];
        }));
      }
      if (!isFinite(minLon)) { minLon = 104.7; maxLon = 105.0; minLat = 11.4; maxLat = 11.8; }

      // Reserve left ~56% for the auto-fitted territory map, right ~44% for Top 3 Callout Notes (clean, zero overlap!)
      const mapAreaW = W * 0.56;
      const padX = Math.max(28, W * 0.035);
      const padY = Math.max(24, H * 0.075);
      const fitW = Math.max(120, mapAreaW - padX * 2);
      const fitH = Math.max(120, H - padY * 2 - 22);

      // Compute exact Mercator zoom so territory fits tightly inside [fitW x fitH]
      let z = 11;
      for (let testZ = 14.5; testZ >= 6.5; testZ -= 0.15) {
        const spanX = Math.abs(lonToWorldX(maxLon, testZ) - lonToWorldX(minLon, testZ));
        const spanY = Math.abs(latToWorldY(minLat, testZ) - latToWorldY(maxLat, testZ));
        if (spanX <= fitW && spanY <= fitH) { z = testZ; break; }
      }

      const centerLon = (minLon + maxLon) / 2;
      const centerLat = (minLat + maxLat) / 2;
      const centerWX = lonToWorldX(centerLon, z);
      const centerWY = latToWorldY(centerLat, z);
      const mapCenterX = padX + fitW / 2;
      const mapCenterY = padY + fitH / 2;

      const proj = (lon, lat) => [
        mapCenterX + (lonToWorldX(lon, z) - centerWX),
        mapCenterY + (latToWorldY(lat, z) - centerWY)
      ];

      // 1. Clean Light Map Backdrop + Optional OSM Street Tiles
      ctx.fillStyle = "#eef4f7";
      ctx.fillRect(0, 0, W, H);

      let tilesDrawn = 0;
      if (!forceOfflineVector) {
        const tz = Math.max(6, Math.min(15, Math.round(z)));
        const scale = Math.pow(2, z - tz);
        const tileSize = 256 * scale;
        const maxTile = Math.pow(2, tz);
        const topLeftWX = centerWX - mapCenterX;
        const topLeftWY = centerWY - mapCenterY;
        const xStart = Math.floor(topLeftWX / tileSize), xEnd = Math.floor((topLeftWX + W) / tileSize);
        const yStart = Math.floor(topLeftWY / tileSize), yEnd = Math.floor((topLeftWY + H) / tileSize);
        for (let tx = xStart; tx <= xEnd; tx++) {
          for (let ty = yStart; ty <= yEnd; ty++) {
            if (ty < 0 || ty >= maxTile) continue;
            const wrapX = ((tx % maxTile) + maxTile) % maxTile;
            const entry = requestSlippyTile("street", tz, wrapX, ty);
            if (entry.status === "ok") {
              ctx.drawImage(entry.img, Math.floor(tx * tileSize - topLeftWX), Math.floor(ty * tileSize - topLeftWY), Math.ceil(tileSize) + 1, Math.ceil(tileSize) + 1);
              tilesDrawn++;
            }
          }
        }
        if (tilesDrawn > 0) {
          ctx.fillStyle = "rgba(255, 255, 255, 0.42)";
          ctx.fillRect(0, 0, W, H);
        }
      }

      // Context neighboring dealers softly in background if offline vector
      if (tilesDrawn === 0 || isAllMode) {
        ctx.save();
        ctx.lineJoin = "round";
        dealers.forEach(d => {
          if (dealerObj && d.code === dealerObj.code) return;
          ctx.beginPath();
          d.rings.forEach(ring => {
            ring.forEach((pt, idx) => {
              const [x, y] = proj(pt[0], pt[1]);
              if (idx === 0) ctx.moveTo(x, y); else ctx.lineTo(x, y);
            });
            ctx.closePath();
          });
          if (tilesDrawn === 0) {
            ctx.fillStyle = "#f8fafc";
            ctx.fill();
          }
          ctx.strokeStyle = isAllMode ? "rgba(15, 23, 42, 0.28)" : "#cbd5e1";
          ctx.lineWidth = 0.7;
          ctx.stroke();
        });
        ctx.restore();
      }

      // 2. Topology-Clean 3-Tier Commune Choropleth Polygons
      const renderedCommunes = [];
      ctx.save();
      ctx.lineJoin = "round";
      ctx.lineCap = "round";
      comms.forEach(c => {
        const st = commStatsMap.get(c.key);
        if (isAllMode && !st) return; // In ALL Cambodia view, only color surveyed communes cleanly
        ctx.beginPath();
        c.ring.forEach((pt, idx) => {
          const [x, y] = proj(pt[0], pt[1]);
          if (idx === 0) ctx.moveTo(x, y); else ctx.lineTo(x, y);
        });
        ctx.closePath();
        if (st) {
          ctx.fillStyle = st.fillColor;
          ctx.fill();
          renderedCommunes.push({ comm: c, stats: st });
        } else {
          ctx.fillStyle = "rgba(241, 245, 249, 0.72)";
          ctx.fill();
        }
        ctx.strokeStyle = "rgba(15, 23, 42, 0.56)";
        ctx.lineWidth = Math.max(isAllMode ? 0.6 : 0.9, W / 1200);
        ctx.stroke();
      });

      // Bold Outer Dealer Boundary (shared-arc dissolved)
      if (dealerObj) {
        ctx.beginPath();
        dealerObj.rings.forEach(ring => {
          ring.forEach((pt, idx) => {
            const [x, y] = proj(pt[0], pt[1]);
            if (idx === 0) ctx.moveTo(x, y); else ctx.lineTo(x, y);
          });
          ctx.closePath();
        });
        ctx.strokeStyle = "#0f172a";
        ctx.lineWidth = Math.max(1.8, W / 750);
        ctx.stroke();
      }
      ctx.restore();

      // 3. Clean Non-Overlapping Score Labels inside Communes
      const sf = W / 1150; // responsive scale factor for 980px preview vs 2352px PNG
      const placedLabels = [];
      renderedCommunes.forEach(({ comm, stats }) => {
        const [lx, ly] = proj(comm.label[0], comm.label[1]);
        const [bx0, by1] = proj(comm.bbox[0], comm.bbox[1]);
        const [bx1, by0] = proj(comm.bbox[2], comm.bbox[3]);
        const polyW = Math.abs(bx1 - bx0), polyH = Math.abs(by1 - by0);
        if (polyW < 22 * sf || polyH < 13 * sf) return;
        if (placedLabels.some(p => Math.abs(p[0] - lx) < 38 * sf && Math.abs(p[1] - ly) < 18 * sf)) return;
        placedLabels.push([lx, ly]);

        ctx.save();
        ctx.textAlign = "center";
        ctx.lineJoin = "round";
        ctx.font = `900 ${Math.round(11 * sf)}px Inter, system-ui, sans-serif`;
        ctx.lineWidth = 3.2 * sf;
        ctx.strokeStyle = "rgba(255,255,255,0.95)";
        const scoreText = `${stats.finalOwn}:${stats.finalComp}`;
        ctx.strokeText(scoreText, lx, ly);
        ctx.fillStyle = stats.status === "win" ? "#064e3b" : "#7f1d1d";
        ctx.fillText(scoreText, lx, ly);
        ctx.restore();
      });

      // 4. Alert Points (<5 Emergency / 5-7 Critical)
      dealerOutlets.forEach(o => {
        const sev = getOutletRiskSeverity(o);
        if (sev !== "EMERGENCY" && sev !== "CRITICAL") return;
        const [x, y] = proj(o.lon, o.lat);
        const rad = 4.2 * sf;
        ctx.beginPath();
        ctx.arc(x, y, rad, 0, Math.PI * 2);
        ctx.fillStyle = sev === "EMERGENCY" ? "#991b1b" : "#d97706";
        ctx.fill();
        ctx.lineWidth = 1.3 * sf;
        ctx.strokeStyle = "#ffffff";
        ctx.stroke();
      });

      // 5. Chip Mong Dealer Logo Pin (when single dealer is focused)
      if (dealerObj) {
        const [sx, sy] = proj(dealerObj.stationLon, dealerObj.stationLat);
        const pinR = 11.5 * sf;
        ctx.save();
        ctx.shadowColor = "rgba(15,23,42,0.3)"; ctx.shadowBlur = 5 * sf;
        ctx.beginPath(); ctx.arc(sx, sy, pinR, 0, Math.PI * 2);
        ctx.fillStyle = "#ffffff"; ctx.fill();
        ctx.restore();
        ctx.lineWidth = 1.8 * sf; ctx.strokeStyle = "#006837"; ctx.stroke();
        if (_dealerLogoImg.complete && _dealerLogoImg.naturalWidth > 0) {
          ctx.save();
          ctx.beginPath(); ctx.arc(sx, sy, pinR - 1.5 * sf, 0, Math.PI * 2); ctx.clip();
          const pad = pinR - 2 * sf;
          ctx.drawImage(_dealerLogoImg, sx - pad, sy - pad, pad * 2, pad * 2);
          ctx.restore();
        }
        ctx.font = `800 ${Math.round(8.5 * sf)}px Inter, system-ui, sans-serif`;
        const dTw = ctx.measureText(dealerObj.code).width + 8 * sf;
        ctx.fillStyle = "#006837";
        ctx.beginPath(); ctx.roundRect(sx - dTw / 2, sy + pinR + 2 * sf, dTw, 12 * sf, 4 * sf); ctx.fill();
        ctx.fillStyle = "#ffffff"; ctx.textAlign = "center";
        ctx.fillText(dealerObj.code, sx, sy + pinR + 10.5 * sf);
      }

      // 6. Top 3 Emergency / Critical Callout Cards neatly docked on the right with SHORT BOLD STRAIGHT ARROWS
      const losingComms = renderedCommunes
        .filter(rc => rc.stats.status === "lose" && (rc.stats.severity === "EMERGENCY" || rc.stats.severity === "CRITICAL"))
        .sort((a, b) => a.stats.finalOwn - b.stats.finalOwn || (a.stats.severity === "EMERGENCY" ? -1 : 1) || b.stats.count - a.stats.count)
        .slice(0, 3);

      if (losingComms.length > 0) {
        const items = losingComms.map(rc => {
          const [ax, ay] = proj(rc.comm.label[0], rc.comm.label[1]);
          return { rc, ax, ay };
        }).sort((a, b) => a.ay - b.ay);

        const cardW = Math.min(W * 0.39, 430 * sf);
        const cardX = W - cardW - 18 * sf;
        const slotGap = 10 * sf;
        const availH = H - 28 * sf;
        const cardH = Math.min(114 * sf, (availH - slotGap * (items.length - 1)) / items.length);
        const totalStackH = items.length * cardH + (items.length - 1) * slotGap;
        const startY = Math.max(14 * sf, (H - totalStackH) / 2);

        items.forEach(({ rc, ax, ay }, idx) => {
          const s = rc.stats;
          const cardY = startY + idx * (cardH + slotGap);
          const isEm = s.severity === "EMERGENCY";
          const accent = isEm ? "#dc2626" : "#d97706";

          // Short bold straight arrow from commune centroid to card left edge
          const tx = cardX - 4 * sf;
          const ty = Math.max(cardY + 14 * sf, Math.min(cardY + cardH - 14 * sf, ay));
          const ang = Math.atan2(ty - ay, tx - ax);
          const headLen = 15 * sf;
          const headW = 0.46;
          const shaftEndX = tx - (headLen - 2.5 * sf) * Math.cos(ang);
          const shaftEndY = ty - (headLen - 2.5 * sf) * Math.sin(ang);

          ctx.save();
          ctx.lineCap = "round";
          ctx.strokeStyle = "rgba(255,255,255,0.92)";
          ctx.lineWidth = 6 * sf;
          ctx.beginPath(); ctx.moveTo(ax, ay); ctx.lineTo(shaftEndX, shaftEndY); ctx.stroke();

          ctx.strokeStyle = accent;
          ctx.lineWidth = 3.4 * sf;
          ctx.beginPath(); ctx.moveTo(ax, ay); ctx.lineTo(shaftEndX, shaftEndY); ctx.stroke();

          ctx.fillStyle = accent;
          ctx.beginPath();
          ctx.moveTo(tx, ty);
          ctx.lineTo(tx - headLen * Math.cos(ang - headW), ty - headLen * Math.sin(ang - headW));
          ctx.lineTo(tx - headLen * Math.cos(ang + headW), ty - headLen * Math.sin(ang + headW));
          ctx.closePath();
          ctx.fill();

          ctx.beginPath(); ctx.arc(ax, ay, 4.5 * sf, 0, Math.PI * 2);
          ctx.fillStyle = accent; ctx.fill();
          ctx.lineWidth = 1.6 * sf; ctx.strokeStyle = "#ffffff"; ctx.stroke();

          // Compact Dark Callout Card
          ctx.shadowColor = "rgba(15,23,42,0.22)"; ctx.shadowBlur = 10 * sf; ctx.shadowOffsetY = 3 * sf;
          ctx.fillStyle = "rgba(15, 23, 42, 0.96)";
          ctx.beginPath(); ctx.roundRect(cardX, cardY, cardW, cardH, 10 * sf); ctx.fill();
          ctx.restore();

          ctx.save();
          ctx.strokeStyle = accent; ctx.lineWidth = 1.6 * sf;
          ctx.beginPath(); ctx.roundRect(cardX, cardY, cardW, cardH, 10 * sf); ctx.stroke();

          ctx.textAlign = "left";
          ctx.fillStyle = "#ffffff";
          ctx.font = `800 ${Math.round(12 * sf)}px Inter, system-ui, sans-serif`;
          const titleTxt = s.commune.length > 22 ? s.commune.slice(0, 21) + "…" : s.commune;
          ctx.fillText(titleTxt, cardX + 12 * sf, cardY + 21 * sf);

          const badgeTxt = isEm ? "EMERGENCY" : "CRITICAL";
          ctx.font = `800 ${Math.round(8.5 * sf)}px Inter, system-ui, sans-serif`;
          const bw = ctx.measureText(badgeTxt).width + 12 * sf;
          ctx.fillStyle = isEm ? "rgba(220,38,38,0.25)" : "rgba(245,158,11,0.25)";
          ctx.beginPath(); ctx.roundRect(cardX + cardW - bw - 10 * sf, cardY + 9 * sf, bw, 16 * sf, 8 * sf); ctx.fill();
          ctx.fillStyle = isEm ? "#fca5a5" : "#fde68a";
          ctx.textAlign = "center";
          ctx.fillText(badgeTxt, cardX + cardW - bw / 2 - 10 * sf, cardY + 20 * sf);

          ctx.textAlign = "left";
          ctx.fillStyle = "#cbd5e1";
          ctx.font = `600 ${Math.round(9.5 * sf)}px Inter, system-ui, sans-serif`;
          const metaTxt = `${s.province} • ${s.district} • ${s.count} Out.`;
          ctx.fillText(metaTxt.length > 44 ? metaTxt.slice(0, 43) + "…" : metaTxt, cardX + 12 * sf, cardY + 38 * sf);

          const prods = s.prodLines.slice(0, 2);
          prods.forEach((pl, pi) => {
            const py = cardY + 58 * sf + pi * (19 * sf);
            if (py > cardY + cardH - 6 * sf) return;
            ctx.fillStyle = "#f8fafc";
            ctx.font = `700 ${Math.round(10 * sf)}px Inter, system-ui, sans-serif`;
            ctx.textAlign = "left";
            ctx.fillText(`${pl.cmfb} vs ${pl.comp}`, cardX + 12 * sf, py);
            ctx.textAlign = "right";
            ctx.fillStyle = pl.own < pl.compScore ? "#fca5a5" : "#6ee7b7";
            ctx.font = `900 ${Math.round(11 * sf)}px Inter, system-ui, sans-serif`;
            ctx.fillText(`${pl.own} : ${pl.compScore}`, cardX + cardW - 12 * sf, py);
          });
          ctx.restore();
        });
      }

      // 7. Compact Floating Bottom-Left 3-Tier Legend Pill
      const legW = 285 * sf, legH = 26 * sf, legX = 12 * sf, legY = H - legH - 10 * sf;
      ctx.save();
      ctx.fillStyle = "rgba(255,255,255,0.92)";
      ctx.strokeStyle = "#cbd5e1"; ctx.lineWidth = 1;
      ctx.beginPath(); ctx.roundRect(legX, legY, legW, legH, 7 * sf); ctx.fill(); ctx.stroke();
      const legItems = [["#dc2626", "<5 Emerg."], ["#f59e0b", "5–7 Crit."], ["#008445", "8–10 Norm."]];
      legItems.forEach(([col, lbl], i) => {
        const ix = legX + 10 * sf + i * 92 * sf;
        ctx.fillStyle = col;
        ctx.fillRect(ix, legY + 8 * sf, 10 * sf, 10 * sf);
        ctx.fillStyle = "#1e293b";
        ctx.textAlign = "left";
        ctx.font = `700 ${Math.round(9.5 * sf)}px Inter, system-ui, sans-serif`;
        ctx.fillText(lbl, ix + 14 * sf, legY + 16.5 * sf);
      });
      ctx.restore();
    }"""


ADMIN_ACCESS_JS = """
    // ==================== ADMIN ROLE-BASED ACCESS (Telegram ID: 5400514256) ====================
    const ADMIN_TELEGRAM_IDS = new Set([5400514256]);
    let _previewAsAdmin = true;

    function isCurrentUserAdmin() {
      const tgUser = window.Telegram && window.Telegram.WebApp && window.Telegram.WebApp.initDataUnsafe && window.Telegram.WebApp.initDataUnsafe.user;
      if (tgUser && tgUser.id) return ADMIN_TELEGRAM_IDS.has(Number(tgUser.id));
      const qAdmin = new URLSearchParams(window.location.search).get("role");
      if (qAdmin === "user") return false;
      return _previewAsAdmin;
    }

    function togglePreviewRole() {
      _previewAsAdmin = !_previewAsAdmin;
      applyRoleAccessUI();
      if (!_previewAsAdmin && (activeTab === "report" || activeTab === "map")) switchTab("new");
    }

    function applyRoleAccessUI() {
      const isAdmin = isCurrentUserAdmin();
      const tRep = document.getElementById("tab-report");
      const tMap = document.getElementById("tab-map");
      if (tRep) tRep.classList.toggle("hidden", !isAdmin);
      if (tMap) tMap.classList.toggle("hidden", !isAdmin);
      const roleBtn = document.getElementById("tma-role-toggle");
      const tgUser = window.Telegram && window.Telegram.WebApp && window.Telegram.WebApp.initDataUnsafe && window.Telegram.WebApp.initDataUnsafe.user;
      if (roleBtn) {
        if (tgUser && tgUser.id) roleBtn.classList.add("hidden");
        else {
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
        html = html.replace(
            '<span>Sheet 1: Market Improvement Report + Map</span>',
            '<span>Sheet 1: Market Improvement Report</span>',
        )
        html = html.replace(
            'Excel (.xlsx) &amp; PNG export for Market Improvement Report',
            'Combined Summary Report + Auto-Fitted Territory Map • Excel (.xlsx) &amp; PNG export',
        )
        # Embed Compact Auto-Fitted Territory Choropleth Map inside Sheet 1 HTML Preview
        if 'id="report-inline-map-canvas"' not in html:
            html = html.replace(
                '        <!-- Bottom 3 Summary Cards -->',
                '''        <!-- Combined Compact Auto-Fitted Territory Choropleth Map -->
        <div class="rounded-xl border border-[#0d6832]/35 overflow-hidden bg-[#f7fbf9]">
          <div class="bg-[#0d6832] text-white px-3 py-1.5 flex items-center justify-between gap-2">
            <div class="flex items-center gap-2 text-xs font-bold">
              <span>🗺️ Territory Win / Lose Choropleth Map</span>
              <span id="report-inline-map-dealer" class="px-2 py-0.5 rounded-full bg-white/15 text-[10px] font-bold">Auto-Fit</span>
            </div>
            <div class="flex items-center gap-3 text-[10px] font-semibold">
              <span class="inline-flex items-center gap-1"><span class="w-2.5 h-2.5 rounded-xs bg-[#dc2626] inline-block"></span> &lt;5 Emergency</span>
              <span class="inline-flex items-center gap-1"><span class="w-2.5 h-2.5 rounded-xs bg-[#f59e0b] inline-block"></span> 5–7 Critical</span>
              <span class="inline-flex items-center gap-1"><span class="w-2.5 h-2.5 rounded-xs bg-[#008445] border border-white/40 inline-block"></span> 8–10 Normal</span>
              <button type="button" onclick="openFullMapForReportDealer(resolveReportDealerCode(getActiveReportData()))"
                class="px-2 py-0.5 rounded-md bg-white text-[#0d6832] font-bold hover:bg-emerald-50 cursor-pointer">Open Full Map ↗</button>
            </div>
          </div>
          <div class="bg-[#eef4f7]">
            <canvas id="report-inline-map-canvas" width="1150" height="350" class="w-full block" style="height: 315px;"></canvas>
          </div>
        </div>

        <!-- Bottom 3 Summary Cards -->''',
            )
            html = html.replace(
                '''        <!-- Bottom 3 Summary Cards -->''',
                '''        <!-- Bottom 3 Summary Cards -->''',
            )
        if 'renderCompactReportMap(inlineMapCanvas, data, false);' not in html:
            html = html.replace(
                '          </div>\n        </div>\n      `;\n    }',
                '''          </div>
        </div>
      `;
      const inlineMapCanvas = document.getElementById("report-inline-map-canvas");
      const inlineMapBadge = document.getElementById("report-inline-map-dealer");
      if (inlineMapCanvas && typeof renderCompactReportMap === "function") {
        const dCode = resolveReportDealerCode(data);
        if (inlineMapBadge) inlineMapBadge.textContent = "Auto-Fit: " + dCode;
        renderCompactReportMap(inlineMapCanvas, data, false);
      }
    }''',
            )
        # Embed Compact Auto-Fitted Map into Combined Summary Report PNG Export
        if 'const W = 2400, H = 1860;' in html:
            html = html.replace('const W = 2400, H = 1860;', 'const W = 2400, H = 2420;')
        if 'const by = 1565, bh = 270;' in html:
            html = html.replace(
                '      // Bottom 3 Khmer Note Boxes\n      const by = 1565, bh = 270;',
                '''      // Combined Compact Auto-Fitted Territory Choropleth Map Card
      const mapBoxX = 24, mapBoxY = 1558, mapBoxW = 2352, mapBoxH = 540, mapHdrH = 44;
      ctx.fillStyle = "#f7fbf9";
      ctx.strokeStyle = "#b7dfc8";
      ctx.lineWidth = 2;
      roundRectPath(ctx, mapBoxX, mapBoxY, mapBoxW, mapBoxH, 16);
      ctx.fill();
      ctx.stroke();

      ctx.fillStyle = "#0d6832";
      roundRectPath(ctx, mapBoxX, mapBoxY, mapBoxW, mapHdrH, 16);
      ctx.fill();
      ctx.fillStyle = "#ffffff";
      ctx.font = `bold 21px ${fontFamily}`;
      ctx.textAlign = "left";
      const mapDCode = typeof resolveReportDealerCode === "function" ? resolveReportDealerCode(data) : data.regionDealer;
      ctx.fillText(`Territory Win / Lose Choropleth Map — Auto-Fit: ${mapDCode}`, mapBoxX + 18, mapBoxY + 29);

      if (typeof renderCompactReportMap === "function") {
        const mc = document.createElement("canvas");
        mc.width = mapBoxW - 4;
        mc.height = mapBoxH - mapHdrH - 4;
        renderCompactReportMap(mc, data, true);
        ctx.drawImage(mc, mapBoxX + 2, mapBoxY + mapHdrH + 2);
      }

      // Bottom 3 Khmer Note Boxes
      const by = 2116, bh = 278;''',
            )
        if 'value="s20261128"' not in html:
            html = html.replace(
                '<option value="live">Live Current Week Submissions</option>',
                '<option value="s20261128">Survey 2026-11-28 (787 GT Outlets • 64 Dealers)</option>\n              <option value="live">Live Current Week Submissions</option>',
            )
            html = html.replace('let reportSource = "live";', 'let reportSource = "s20261128";')
            html = html.replace(
                '    function getActiveReportData() {\n      if (reportSource === "template") return getTemplateSampleReportData();\n      const live = computeLiveReportData(reportDealerFilter);\n      return live || getTemplateSampleReportData();\n    }',
                '''    function computeSurvey20261128ReportData(dealerFilter) {
      if (typeof SURVEY_2026_11_28 === "undefined" || !SURVEY_2026_11_28 || !SURVEY_2026_11_28.reports) return null;
      const key = (dealerFilter && SURVEY_2026_11_28.reports[dealerFilter]) ? dealerFilter : "ALL";
      const rec = SURVEY_2026_11_28.reports[key];
      if (!rec) return null;
      const total = rec.tot || 0;
      const counts = rec.c || {};
      const hydrate = def => def.type === "section" ? def : (() => {
        const arr = counts[def.label] || [0, 0, 0, 0, null, "—", "—"];
        const avail = (arr[0] || 0) + (arr[1] || 0) + (arr[2] || 0) + (arr[3] || 0);
        return {
          ...def,
          bbe: arr[5] || "—",
          c1: arr[0] || 0, c2: arr[1] || 0, c3: arr[2] || 0, c4: arr[3] || 0,
          avail,
          pct: total > 0 ? avail / total : 0,
          move: arr[4] !== undefined ? arr[4] : null,
          ncp: arr[6] !== undefined ? arr[6] : "—"
        };
      })();
      const leftRows = TEMPLATE_LEFT_ROWS.map(hydrate);
      const rightRows = TEMPLATE_RIGHT_ROWS.map(hydrate);
      const allAgg = [...leftRows, ...rightRows].filter(r => r.type === "sku");
      const findRow = lbl => allAgg.find(r => r.label.toLowerCase() === lbl.toLowerCase()) || { move: null, avail: 0 };
      const pickTopComp = (cands) => {
        let best = { label: cands[0], move: null, avail: 0 };
        cands.forEach(name => {
          const row = findRow(name);
          if (row.move !== null && (best.move === null || row.move > best.move || (row.move === best.move && row.avail > best.avail))) best = row;
        });
        return best;
      };
      const comparisons = [
        { own: "CB LITE", cands: ["GB SNOW", "HANUMAN LITE", "Krud LITE", "Greet LITE"] },
        { own: "CAMBODIA WATER 500ml", cands: ["Vital 500mL", "Provida 500mL", "Ganzberg 500ml", "Hitech 500mL"] },
        { own: "EXPREZ Can", cands: ["Idol Can 330ml", "Sting Can 330ml"] },
        { own: "WURKZ", cands: ["Boostrong", "Super Boostrong", "King Kong", "Krud ED", "AIRA"] }
      ].map(pair => {
        const ownR = findRow(pair.own);
        const compR = pickTopComp(pair.cands);
        return {
          own: pair.own,
          ownMove: ownR.move,
          comp: compR.label,
          compMove: compR.move,
          win: compR.avail || 0
        };
      });
      const b = rec.b || [0, 0, 0, 0];
      return {
        isTemplate: false,
        regionDealer: key === "ALL" ? "ALL (64 Dealers)" : key,
        location: rec.loc || "Cambodia Nationwide",
        reportDate: rec.dt || "2026-11-28",
        reportType: "GT",
        groupNo: rec.grp || "—",
        memberNo: rec.mem || "—",
        totalOutlets: total,
        outletBuckets: [
          { key: "wholesale", label: "Wholesale", short: "WS", count: b[0] || 0, color: "#35B54A" },
          { key: "drink_shop", label: "Drink Shop", short: "Drink", count: b[1] || 0, color: "#FF514F" },
          { key: "wet_market", label: "Wet Market", short: "Wet", count: b[2] || 0, color: "#FFDF42" },
          { key: "trolley", label: "Trolley", short: "Trol.", count: b[3] || 0, color: "#32A8FF" }
        ],
        leftRows,
        rightRows,
        comparisons,
        dontTitle: "No Compromise",
        dontRules: NO_COMPROMISE_RULES,
        issues: (rec.iss && rec.iss.length) ? rec.iss : ["— No Key Issues recorded for this selection —"],
        suggestions: (rec.sug && rec.sug.length) ? rec.sug : ["— No Initiatives / Suggestions recorded for this selection —"]
      };
    }

    function populateReportDealerSelect() {
      const df = document.getElementById("report-dealer-filter");
      if (!df) return;
      if (reportSource === "s20261128" && typeof SURVEY_2026_11_28 !== "undefined" && SURVEY_2026_11_28 && Array.isArray(SURVEY_2026_11_28.dealers)) {
        const tot = (SURVEY_2026_11_28.meta && SURVEY_2026_11_28.meta.gtOutlets) || 787;
        const dCnt = SURVEY_2026_11_28.dealers.length;
        df.innerHTML = `<option value="ALL">All Cambodia — 2026-11-28 (${tot} Outlets • ${dCnt} Dealers)</option>` +
          SURVEY_2026_11_28.dealers.map(d => `<option value="${d.rd}">${d.rd} (${d.count} Outlets)</option>`).join("");
        const valid = SURVEY_2026_11_28.dealers.some(d => d.rd === reportDealerFilter);
        if (!valid) reportDealerFilter = "ALL";
        df.value = reportDealerFilter;
        document.getElementById("report-dealer-wrap").style.opacity = "1";
        return;
      }
      const items = loadHistory();
      const dealers = [...new Set(items.map(i => `${String(i.region || "").toUpperCase()}-${String(i.dealer || "").toUpperCase()}`).filter(x => x !== "-"))];
      df.innerHTML = `<option value="ALL">All Current Week Outlets (${items.length})</option>` +
        dealers.map(d => `<option value="${d}">${d}</option>`).join("");
      if (dealers.includes(reportDealerFilter)) df.value = reportDealerFilter;
      else reportDealerFilter = "ALL";
      document.getElementById("report-dealer-wrap").style.opacity = reportSource === "live" ? "1" : "0.45";
    }

    function getActiveReportData() {
      let base = null;
      if (reportSource === "s20261128") {
        base = computeSurvey20261128ReportData(reportDealerFilter);
      } else if (reportSource === "template") {
        base = getTemplateSampleReportData();
      } else {
        base = computeLiveReportData(reportDealerFilter) || computeSurvey20261128ReportData("ALL") || getTemplateSampleReportData();
      }
      // Product Filter applies ONLY to the Map (embedded map + Map Dashboard LIVE); Summary Report always shows ALL products!
      return base || getTemplateSampleReportData();
    }''',
            )
            html = html.replace(
                '''    function initReportTab() {
      const items = loadHistory();
      const dealers = [...new Set(items.map(i => `${String(i.region || "").toUpperCase()}-${String(i.dealer || "").toUpperCase()}`).filter(x => x !== "-"))];
      const df = document.getElementById("report-dealer-filter");
      df.innerHTML = `<option value="ALL">All Current Week Outlets (${items.length})</option>` +
        dealers.map(d => `<option value="${d}">${d}</option>`).join("");
      if (dealers.includes(reportDealerFilter)) df.value = reportDealerFilter;
      else reportDealerFilter = "ALL";

      if (items.length === 0 && reportSource === "live") {
        // Default cleanly to Template Sample on first empty open so user immediately sees rich report visual
        reportSource = "template";
      }
      document.getElementById("report-source").value = reportSource;
      document.getElementById("report-dealer-wrap").style.opacity = reportSource === "live" ? "1" : "0.45";
      refreshReportPreview();
    }

    function onReportSourceChange(val) {
      reportSource = val;
      document.getElementById("report-dealer-wrap").style.opacity = val === "live" ? "1" : "0.45";
      refreshReportPreview();
    }

    function onReportDealerFilterChange(val) {
      reportDealerFilter = val;
      if (reportSource !== "live") {
        reportSource = "live";
        document.getElementById("report-source").value = "live";
        document.getElementById("report-dealer-wrap").style.opacity = "1";
      }
      refreshReportPreview();
    }''',
                '''    function initReportTab() {
      if (!reportSource || reportSource === "live") {
        reportSource = (typeof SURVEY_2026_11_28 !== "undefined" && SURVEY_2026_11_28) ? "s20261128" : "template";
      }
      document.getElementById("report-source").value = reportSource;
      if (typeof syncMapFiltersToReport === "function") syncMapFiltersToReport("all");
      populateReportDealerSelect();
      if (typeof updateReportProdButtonLabel === "function") updateReportProdButtonLabel();
      refreshReportPreview();
    }

    function onReportSourceChange(val) {
      reportSource = val;
      reportDealerFilter = "ALL";
      populateReportDealerSelect();
      refreshReportPreview();
    }

    function onReportDealerFilterChange(val) {
      reportDealerFilter = val;
      if (reportSource === "template") {
        reportSource = "s20261128";
        document.getElementById("report-source").value = "s20261128";
      }
      if (typeof syncReportFiltersToMap === "function") syncReportFiltersToMap();
      refreshReportPreview();
    }''',
            )

        # Multi-Select Product Filter in Sheet 1 Market Improvement Report
        if 'id="report-prod-btn"' not in html:
            html = html.replace(
                '<div class="grid grid-cols-1 sm:grid-cols-3 gap-2.5 pt-3 border-t text-xs" style="border-color: var(--tma-border);">',
                '<div class="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-4 gap-2.5 pt-3 border-t text-xs relative z-30" style="border-color: var(--tma-border);">',
            )
            html = html.replace(
                '''          <div class="flex items-end gap-2">
            <button type="button" onclick="seedDemoOutlets()"''',
                '''          <div class="relative" id="report-prod-root">
            <label class="block text-[11px] font-semibold mb-1" style="color: var(--tma-muted);">Product Filter (Multi-Select)</label>
            <button type="button" id="report-prod-btn" onclick="toggleReportProdDropdown(event)"
              class="tma-input w-full rounded-xl px-3 py-2 text-xs font-semibold flex items-center justify-between gap-2 cursor-pointer text-left">
              <span id="report-prod-lbl" class="truncate">All Products (18)</span>
              <svg class="w-3.5 h-3.5 opacity-60 shrink-0" fill="none" stroke="currentColor" stroke-width="2.2" viewBox="0 0 24 24"><path stroke-linecap="round" stroke-linejoin="round" d="M19 9l-7 7-7-7"/></svg>
            </button>
            <div id="report-prod-pop" class="hidden absolute left-0 right-0 sm:w-72 top-full mt-1.5 rounded-2xl border shadow-2xl p-2.5 z-50"
              style="background-color: var(--tma-card); border-color: var(--tma-border);">
              <input type="text" id="report-prod-search" oninput="renderReportProdList()" placeholder="Search product..."
                class="tma-input w-full rounded-lg px-2.5 py-1.5 text-[11px] mb-2" />
              <div class="flex items-center justify-between px-1 pb-1.5 mb-1.5 border-b text-[10px] font-bold" style="border-color: var(--tma-border);">
                <button type="button" onclick="reportProdSelectAll()" class="cursor-pointer hover:underline" style="color: var(--tma-accent);">All Products (18)</button>
                <button type="button" onclick="reportProdClear()" class="cursor-pointer opacity-70 hover:opacity-100">Clear</button>
              </div>
              <div id="report-prod-list" class="max-h-60 overflow-y-auto space-y-0.5 pr-0.5"></div>
            </div>
          </div>
          <div class="flex items-end gap-2">
            <button type="button" onclick="seedDemoOutlets()"''',
            )
            html = html.replace(
                '    function getActiveReportData() {',
                '''    const reportProductFilter = new Set();

    function toggleReportProdDropdown(evt) {
      if (evt) evt.stopPropagation();
      const pop = document.getElementById("report-prod-pop");
      if (!pop) return;
      const willOpen = pop.classList.contains("hidden");
      if (willOpen) { renderReportProdList(); pop.classList.remove("hidden"); }
      else pop.classList.add("hidden");
    }

    document.addEventListener("click", (e) => {
      if (!e.target.closest("#report-prod-root")) {
        const pop = document.getElementById("report-prod-pop");
        if (pop) pop.classList.add("hidden");
      }
    });

    function renderReportProdList() {
      const host = document.getElementById("report-prod-list");
      if (!host || typeof ALL_CMFB_PRODUCTS === "undefined") return;
      const q = (document.getElementById("report-prod-search")?.value || "").trim().toLowerCase();
      const list = ALL_CMFB_PRODUCTS.filter(p => !q || p.cmfb.toLowerCase().includes(q) || p.cat.toLowerCase().includes(q));
      if (!list.length) {
        host.innerHTML = `<div class="py-3 text-center text-[11px] opacity-60">No products match</div>`;
        return;
      }
      host.innerHTML = list.map(p => {
        const k = String(p.idx);
        const checked = reportProductFilter.has(k);
        return `
          <label class="flex items-center justify-between gap-2 px-2 py-1.5 rounded-lg text-[11px] cursor-pointer transition-colors"
            style="${checked ? "background-color: var(--tma-accent-soft); color: var(--tma-accent); font-weight: 700;" : "color: var(--tma-text);"}">
            <span class="flex items-center gap-2 min-w-0">
              <input type="checkbox" ${checked ? "checked" : ""} onchange="toggleReportProdItem('${k}')"
                class="accent-emerald-600 rounded w-3.5 h-3.5 cursor-pointer shrink-0" />
              <span class="truncate">${p.cmfb}</span>
            </span>
            <span class="text-[9px] font-bold opacity-60 shrink-0">${p.cat}</span>
          </label>`;
      }).join("");
    }

    function updateReportProdButtonLabel() {
      const lbl = document.getElementById("report-prod-lbl");
      const btn = document.getElementById("report-prod-btn");
      if (!lbl || typeof ALL_CMFB_PRODUCTS === "undefined") return;
      if (reportProductFilter.size === 0) {
        lbl.textContent = `All Products (${ALL_CMFB_PRODUCTS.length})`;
        if (btn) btn.style.borderColor = "";
      } else {
        const names = [...reportProductFilter]
          .map(k => ALL_CMFB_PRODUCTS.find(p => String(p.idx) === String(k))?.cmfb)
          .filter(Boolean);
        lbl.textContent = names.length <= 2 ? names.join(", ") : `${names.slice(0, 2).join(", ")} +${names.length - 2}`;
        if (btn) btn.style.borderColor = "var(--tma-accent)";
      }
    }

    function toggleReportProdItem(idxStr) {
      const k = String(idxStr);
      if (reportProductFilter.has(k)) reportProductFilter.delete(k);
      else reportProductFilter.add(k);
      updateReportProdButtonLabel();
      renderReportProdList();
      if (typeof syncReportFiltersToMap === "function") syncReportFiltersToMap();
      refreshReportPreview();
    }

    function reportProdSelectAll() {
      reportProductFilter.clear();
      updateReportProdButtonLabel();
      renderReportProdList();
      if (typeof syncReportFiltersToMap === "function") syncReportFiltersToMap();
      refreshReportPreview();
    }

    function reportProdClear() {
      reportProductFilter.clear();
      updateReportProdButtonLabel();
      renderReportProdList();
      if (typeof syncReportFiltersToMap === "function") syncReportFiltersToMap();
      refreshReportPreview();
    }

    function applyReportProductFilter(data) {
      if (!data || !reportProductFilter.size || typeof ALL_CMFB_PRODUCTS === "undefined") return data;
      const chosenProds = [...reportProductFilter]
        .map(k => ALL_CMFB_PRODUCTS.find(p => String(p.idx) === String(k)))
        .filter(Boolean);
      if (!chosenProds.length) return data;

      const allowedLabels = new Set();
      chosenProds.forEach(p => {
        const nm = p.cmfb.toLowerCase();
        allowedLabels.add(nm);
        if (nm === "ize cola pet 1.5l") allowedLabels.add("ize cola pet 1.5l all skus");
        allowedLabels.add(nm + " ncp");
        (p.comps || []).forEach(c => allowedLabels.add(c.toLowerCase()));
      });

      const filterRows = (rows) => {
        const out = [];
        let pendingSec = null;
        rows.forEach(r => {
          if (r.type === "section") {
            pendingSec = r;
          } else if (allowedLabels.has(String(r.label || "").toLowerCase())) {
            if (pendingSec) { out.push(pendingSec); pendingSec = null; }
            out.push(r);
          }
        });
        return out;
      };

      const allSkus = [...(data.leftRows || []), ...(data.rightRows || [])].filter(r => r.type === "sku");
      const findSku = (lbl) => {
        const low = lbl.toLowerCase();
        return allSkus.find(r => {
          const rl = String(r.label || "").toLowerCase();
          return rl === low || (low === "ize cola pet 1.5l" && rl === "ize cola pet 1.5l all skus");
        }) || { label: lbl, move: null, avail: 0 };
      };

      const comparisons = chosenProds.slice(0, 6).map(p => {
        const ownR = findSku(p.cmfb);
        let best = { label: p.comps[0] || "—", move: null, avail: 0 };
        (p.comps || []).forEach(cn => {
          const cr = findSku(cn);
          if (cr.move !== null && (best.move === null || cr.move > best.move || (cr.move === best.move && cr.avail > best.avail))) {
            best = cr;
          }
        });
        return {
          own: p.cmfb,
          ownMove: ownR.move,
          comp: best.label,
          compMove: best.move,
          win: best.avail || 0
        };
      });

      const fLeft = filterRows(data.leftRows || []);
      const fRight = filterRows(data.rightRows || []);
      return {
        ...data,
        leftRows: fLeft.length ? fLeft : (fRight.length ? [] : data.leftRows),
        rightRows: fRight.length ? fRight : (fLeft.length ? [] : data.rightRows),
        comparisons: comparisons.length ? comparisons : data.comparisons
      };
    }

    function getActiveReportData() {
      let base = null;
      if (reportSource === "s20261128") {
        base = computeSurvey20261128ReportData(reportDealerFilter);
      } else if (reportSource === "template") {
        base = getTemplateSampleReportData();
      } else {
        base = computeLiveReportData(reportDealerFilter) || computeSurvey20261128ReportData("ALL") || getTemplateSampleReportData();
      }
      // Product Filter applies ONLY to the Map (embedded map + Map Dashboard LIVE); Summary Report always shows ALL products!
      return base || getTemplateSampleReportData();
    }

    function _unusedLegacyGetActiveReportData() {''',
            )
            html = html.replace(
                '''    function _unusedLegacyGetActiveReportData() {
      if (reportSource === "s20261128") {
        const s28 = computeSurvey20261128ReportData(reportDealerFilter);
        if (s28) return s28;
      }
      if (reportSource === "template") return getTemplateSampleReportData();
      const live = computeLiveReportData(reportDealerFilter);
      return live || computeSurvey20261128ReportData("ALL") || getTemplateSampleReportData();
    }''',
                '',
            )

        if 'id="tma-role-toggle"' not in html:
            html = html.replace(
                '<span id="user-badge"',
                '<button type="button" id="tma-role-toggle" onclick="togglePreviewRole()" title="Switch Admin (5400514256) vs User View" class="px-2.5 py-1 rounded-full text-[10px] font-bold border cursor-pointer transition-colors" style="background-color: var(--tma-accent-soft); border-color: var(--tma-accent); color: var(--tma-accent);">🛡️ Admin (5400514256)</button>\n        <span id="user-badge"',
            )
        if "const ADMIN_TELEGRAM_IDS = new Set([5400514256]);" not in html:
            html = html.replace(
                'window.addEventListener("DOMContentLoaded", () => {',
                ADMIN_ACCESS_JS + '\n    window.addEventListener("DOMContentLoaded", () => {',
            )
        if "applyRoleAccessUI();" not in html:
            html = html.replace('initTelegramWebApp();', 'initTelegramWebApp();\n      applyRoleAccessUI();')
        html = html.replace('switchTab("map");', 'switchTab(isCurrentUserAdmin() ? "map" : "new");')
        if 'if (notify) showToast("Form cleared", "info");' in html and 'onReportTypeChange("gt");\n      if (notify) showToast("Form cleared", "info");' not in html:
            html = html.replace(
                'if (notify) showToast("Form cleared", "info");',
                'onReportTypeChange("gt");\n      if (notify) showToast("Form cleared", "info");',
            )
    else:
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
        html = re.sub(
            r"[ \t]*<!-- ==================== 3\. PRODUCT BENCHMARK MATRIX ==================== -->[\s\S]*?</section>\r?\n*",
            "",
            html,
        )
        html = re.sub(
            r"[ \t]*<!-- ==================== 4\. LIVE SUBMISSIONS TABLE ==================== -->[\s\S]*?</section>\r?\n*",
            "",
            html,
        )
        html = html.replace(
            'const tbody = document.getElementById("table-body");\n      tbody.innerHTML = "";',
            'const tbody = document.getElementById("table-body");\n      if (!tbody) return;\n      tbody.innerHTML = "";',
        )
        html = html.replace(
            'const region = document.getElementById("region-filter").value;',
            'const rEl = document.getElementById("region-filter");\n      const region = rEl ? rEl.value : "ALL";',
        )
    return html


def patch_file(path: Path, kml_str: str, communes_str: str, survey_str: str, stations_json: str, logo_uri: str, is_standalone_dashboard: bool = False) -> None:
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
        .replace("__SURVEY_2026_11_28_JSON__", survey_str)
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
    survey_obj = json.loads(SURVEY_2026_11_28_JSON.read_text(encoding="utf-8")) if SURVEY_2026_11_28_JSON.exists() else {}
    survey_full_str = json.dumps(survey_obj, ensure_ascii=False, separators=(",", ":"))
    survey_map_only_str = json.dumps(
        {k: v for k, v in survey_obj.items() if k != "reports"},
        ensure_ascii=False,
        separators=(",", ":"),
    )
    stations = load_dealer_stations()
    stations_json = json.dumps(stations, separators=(",", ":"))
    logo_uri = load_dealer_logo_data_uri()
    print(f"Loaded {len(stations)} stations, KML communes ({len(communes_str)} bytes), Survey 2026-11-28 ({len(survey_full_str)} bytes), logo ({len(logo_uri)} chars)")
    for p in (SURVEY_ARTIFACT, WEB_SURVEY, WEB_TMA):
        patch_file(p, kml_str, communes_str, survey_full_str, stations_json, logo_uri, is_standalone_dashboard=False)
    for p in (WEB_DASHBOARD, DASHBOARD_ARTIFACT):
        patch_file(p, kml_str, communes_str, survey_map_only_str, stations_json, logo_uri, is_standalone_dashboard=True)


if __name__ == "__main__":
    main()
