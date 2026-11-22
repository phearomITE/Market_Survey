"""Upgrade Map Dashboard in survey_preview.html & modern_dashboard.html:
1. Embed Map_KML.kml dissolved 65 Dealer Territories & 25 Provinces (app/web/kml_territories.json).
2. Remove all 4 yellow-circled overlay boxes from the map canvas (callouts, movement card, legend box).
3. Replace the red-circled Region View buttons with 5 cascading filters:
   Region -> Dealer -> Province + Category Product -> Product (+ Zoom controls).
"""
from __future__ import annotations

import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
ARTIFACT_DIR = Path(r"C:\Users\User\.gemini\antigravity\brain\2f593a6e-5e22-4c0d-b703-cb2887e564ca")
KML_JSON = ROOT / "app" / "web" / "kml_territories.json"

SURVEY_ARTIFACT = ARTIFACT_DIR / "survey_preview.html"
DASHBOARD_ARTIFACT = ARTIFACT_DIR / "cmfb_white_dashboard.html"
WEB_SURVEY = ROOT / "app" / "web" / "survey_preview.html"
WEB_TMA = ROOT / "app" / "web" / "tma_preview.html"
WEB_DASHBOARD = ROOT / "app" / "web" / "modern_dashboard.html"


NEW_VIEW_MAP_HTML = """    <!-- ==================== VIEW 4: INTERACTIVE WIN / LOSE MAP DASHBOARD ==================== -->
    <section id="view-map" class="hidden space-y-5 spring-in">
      <!-- Clean White Executive Dashboard Wrapper -->
      <div class="bg-white text-slate-900 rounded-3xl p-4 sm:p-6 border border-slate-200/90 shadow-xl space-y-5">

        <!-- 1. Executive Header & Action Bar -->
        <div class="flex flex-wrap items-center justify-between gap-4 pb-4 border-b border-slate-100">
          <div class="flex items-center gap-3.5">
            <div class="w-11 h-11 rounded-2xl bg-emerald-50 border border-emerald-200 flex items-center justify-center shrink-0 shadow-xs">
              <span class="text-xl">🗺️</span>
            </div>
            <div>
              <div class="flex flex-wrap items-center gap-2">
                <h2 class="text-base sm:text-lg font-extrabold text-slate-900 tracking-tight">Own Product Win &amp; Lose Geospatial Dashboard</h2>
                <span id="dash-map-region-badge" class="px-2.5 py-0.5 rounded-full text-[11px] font-bold bg-emerald-50 text-emerald-700 border border-emerald-200">
                  Map_KML.kml • 65 Dealers • 34 Outlets
                </span>
              </div>
              <p class="text-xs text-slate-500 mt-0.5">
                Official <strong>Map_KML.kml</strong> Cambodia dealer territory map comparing <strong>CB LITE</strong>, <strong>CAMBODIA WATER 500ml</strong>, <strong>EXPREZ Can</strong> &amp; <strong>WURKZ</strong> vs. top competitors
              </p>
            </div>
          </div>

          <div class="flex flex-wrap items-center gap-2">
            <button type="button" onclick="downloadDashboardMapPNG()"
              class="tap-spring px-3.5 py-2 rounded-xl text-xs font-bold bg-emerald-50 text-emerald-800 border border-emerald-200 hover:bg-emerald-100 cursor-pointer flex items-center gap-1.5">
              <span>🖼️</span>
              <span>Export Map PNG</span>
            </button>
            <button type="button" onclick="downloadReportExcel()"
              class="tap-spring px-3.5 py-2 rounded-xl text-xs font-bold text-white shadow-sm cursor-pointer flex items-center gap-1.5"
              style="background-color: #0d6832;">
              <span>📥</span>
              <span>Download 2-Sheet Excel (.xlsx)</span>
            </button>
          </div>
        </div>

        <!-- 2. Head-to-Head Product Matchup Selector Cards (Click any card to filter map) -->
        <div>
          <div class="flex flex-wrap items-center justify-between gap-2 mb-2.5">
            <span class="text-xs font-extrabold uppercase tracking-wider text-slate-500">
              Head-to-Head Product Movement Matchups (Click card to filter map &amp; analytics)
            </span>
            <span class="text-[11px] text-slate-400 font-medium">
              Aligned 1:1 with Excel Sheet 1 &amp; Sheet 2 Movement Table
            </span>
          </div>
          <div id="dash-matchup-cards" class="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-5 gap-3"></div>
        </div>

        <!-- 3. Executive 5 KPI Summary Cards -->
        <div id="dash-kpi-cards" class="grid grid-cols-2 sm:grid-cols-3 lg:grid-cols-5 gap-3"></div>

        <!-- 4. Main Interactive Map Stage (8 Cols) + Live Outlet Inspector & Analytics (4 Cols) -->
        <div class="grid grid-cols-1 lg:grid-cols-12 gap-4 items-start">

          <!-- Left 8 Cols: Interactive Cambodia KML Territory Bubble Map Stage -->
          <div class="lg:col-span-8 rounded-2xl border border-slate-200 bg-slate-100/70 overflow-hidden shadow-sm flex flex-col">

            <!-- Map Top Filter Bar (Replaces old Region View buttons: Region, Dealer, Province, Category Product, Product + Zoom) -->
            <div class="bg-white px-3.5 py-3 border-b border-slate-200 space-y-2.5 text-xs">
              <div class="grid grid-cols-2 sm:grid-cols-3 lg:grid-cols-5 gap-2">
                <div>
                  <label for="dash-region-sel" class="block text-[10px] font-extrabold uppercase tracking-wide text-slate-500 mb-1">Region</label>
                  <select id="dash-region-sel" onchange="onDashRegionChange(this.value)"
                    class="w-full rounded-xl bg-slate-50 border border-slate-200 px-2.5 py-1.5 text-xs font-semibold text-slate-800 focus:outline-none focus:border-emerald-600 focus:bg-white">
                    <option value="ALL">All Regions (R1–R8)</option>
                    <option value="R1">R1 (Phnom Penh / PTM6)</option>
                    <option value="R2">R2 (Kandal / Takeo / PV)</option>
                    <option value="R3">R3 (Kampot / SHV / KSP)</option>
                    <option value="R4">R4 (Battambang / Pursat)</option>
                    <option value="R5">R5 (Siem Reap / BMC / KT)</option>
                    <option value="R6">R6 (Kampong Cham / TKM)</option>
                    <option value="R7">R7 (Kratie / STR / RTK / MDK)</option>
                    <option value="R8">R8 (Preah Vihear / OMC)</option>
                  </select>
                </div>

                <div>
                  <label for="dash-dealer-sel" class="block text-[10px] font-extrabold uppercase tracking-wide text-slate-500 mb-1">Dealer</label>
                  <select id="dash-dealer-sel" onchange="onDashDealerChange(this.value)"
                    class="w-full rounded-xl bg-slate-50 border border-slate-200 px-2.5 py-1.5 text-xs font-semibold text-slate-800 focus:outline-none focus:border-emerald-600 focus:bg-white">
                    <option value="ALL">All 65 Dealers</option>
                  </select>
                </div>

                <div>
                  <label for="dash-province-sel" class="block text-[10px] font-extrabold uppercase tracking-wide text-slate-500 mb-1">Province</label>
                  <select id="dash-province-sel" onchange="onDashProvinceChange(this.value)"
                    class="w-full rounded-xl bg-slate-50 border border-slate-200 px-2.5 py-1.5 text-xs font-semibold text-slate-800 focus:outline-none focus:border-emerald-600 focus:bg-white">
                    <option value="ALL">All 25 Provinces</option>
                  </select>
                </div>

                <div>
                  <label for="dash-cat-sel" class="block text-[10px] font-extrabold uppercase tracking-wide text-slate-500 mb-1">Category Product</label>
                  <select id="dash-cat-sel" onchange="onDashCategoryChange(this.value)"
                    class="w-full rounded-xl bg-slate-50 border border-slate-200 px-2.5 py-1.5 text-xs font-semibold text-slate-800 focus:outline-none focus:border-emerald-600 focus:bg-white">
                    <option value="ALL">All Categories</option>
                    <option value="BEER">BEER</option>
                    <option value="BEVERAGE">BEVERAGE</option>
                    <option value="WATER">WATER</option>
                  </select>
                </div>

                <div class="col-span-2 sm:col-span-1">
                  <label for="dash-prod-sel" class="block text-[10px] font-extrabold uppercase tracking-wide text-slate-500 mb-1">Product</label>
                  <select id="dash-prod-sel" onchange="onDashProductDropdownChange(this.value)"
                    class="w-full rounded-xl bg-slate-50 border border-slate-200 px-2.5 py-1.5 text-xs font-semibold text-slate-800 focus:outline-none focus:border-emerald-600 focus:bg-white">
                    <option value="all">All 4 Key Products</option>
                    <option value="0">CB LITE (vs GB SNOW)</option>
                    <option value="1">CAMBODIA WATER 500ml (vs Vital)</option>
                    <option value="2">EXPREZ Can (vs Idol Can 330ml)</option>
                    <option value="3">WURKZ (vs Boostrong)</option>
                  </select>
                </div>
              </div>

              <!-- Secondary Compact Row: Source, Outcome, Search, and Map Zoom Controls -->
              <div class="flex flex-wrap items-center justify-between gap-2 pt-2 border-t border-slate-100">
                <div class="flex flex-wrap items-center gap-2 flex-1 min-w-[240px]">
                  <select id="dash-source-sel" onchange="onDashSourceChange(this.value)"
                    class="rounded-lg bg-slate-50 border border-slate-200 px-2.5 py-1 text-[11px] font-semibold text-slate-700">
                    <option value="template">R1-PTM6 Benchmark (34 Outlets)</option>
                    <option value="live">Live Current-Week Submissions</option>
                  </select>
                  <select id="dash-result-sel" onchange="onDashResultChange(this.value)"
                    class="rounded-lg bg-slate-50 border border-slate-200 px-2.5 py-1 text-[11px] font-semibold text-slate-700">
                    <option value="ALL">All Outcomes</option>
                    <option value="Win">● Win Only</option>
                    <option value="Lose">● Lose Only</option>
                    <option value="Tie">● Tie Only</option>
                  </select>
                  <input type="text" id="dash-search-inp" oninput="onDashSearchInput(this.value)"
                    placeholder="🔍 Search outlet or dealer..."
                    class="flex-1 min-w-[140px] max-w-[220px] rounded-lg bg-slate-50 border border-slate-200 px-2.5 py-1 text-[11px] font-medium text-slate-800 focus:outline-none focus:border-emerald-600 focus:bg-white" />
                </div>

                <div class="flex items-center gap-1.5 shrink-0">
                  <button type="button" onclick="zoomDashMap(1.25)" title="Zoom In"
                    class="tap-spring w-7 h-7 rounded-lg bg-slate-100 hover:bg-slate-200 border border-slate-200 text-slate-800 font-bold flex items-center justify-center cursor-pointer">
                    ＋
                  </button>
                  <button type="button" onclick="zoomDashMap(0.8)" title="Zoom Out"
                    class="tap-spring w-7 h-7 rounded-lg bg-slate-100 hover:bg-slate-200 border border-slate-200 text-slate-800 font-bold flex items-center justify-center cursor-pointer">
                    －
                  </button>
                  <button type="button" onclick="resetDashboardMapFilters()" title="Reset Filters & Map View"
                    class="tap-spring px-2.5 py-1 rounded-lg bg-slate-100 hover:bg-slate-200 border border-slate-200 text-slate-700 text-[11px] font-semibold cursor-pointer">
                    ↺ Reset
                  </button>
                </div>
              </div>
            </div>

            <!-- Clean Unobstructed KML Map Canvas (Zero Overlay Cards) -->
            <div class="relative w-full bg-[#e8ecf0] select-none overflow-hidden" style="aspect-ratio: 2048 / 1760;">
              <canvas id="dash-map-canvas" width="1600" height="1375"
                class="w-full h-full block cursor-grab active:cursor-grabbing"></canvas>

              <!-- Floating Hover Tooltip (shown only when hovering an outlet bubble) -->
              <div id="dash-map-tooltip"
                class="hidden pointer-events-none absolute z-20 bg-slate-900/95 text-white rounded-xl px-3 py-2 text-[11px] shadow-xl border border-slate-700 max-w-[260px]">
              </div>
            </div>

            <!-- Clean Map Footer Bar: Inline Color Legend & KML Layer Toggles -->
            <div class="bg-white px-3.5 py-2.5 border-t border-slate-200 flex flex-wrap items-center justify-between gap-2 text-[11px] text-slate-600">
              <div class="flex flex-wrap items-center gap-3">
                <span class="inline-flex items-center gap-1.5 font-bold text-emerald-700">
                  <span class="w-3 h-3 rounded-full bg-[#2ea043] border-2 border-[#14692f]"></span> Win (CMFB)
                </span>
                <span class="inline-flex items-center gap-1.5 font-bold text-rose-700">
                  <span class="w-3 h-3 rounded-full bg-[#c0392b] border-2 border-[#7a1818]"></span> Lose (Competitor)
                </span>
                <span class="inline-flex items-center gap-1.5 font-bold text-amber-700">
                  <span class="w-3 h-3 rounded-full bg-[#f5b400] border-2 border-[#a06e00]"></span> Tie
                </span>
                <span class="text-slate-300">|</span>
                <label class="inline-flex items-center gap-1.5 cursor-pointer font-semibold">
                  <input type="checkbox" id="dash-chk-halos" checked onchange="toggleDashMapLayer('halos', this.checked)" class="rounded text-emerald-600" />
                  <span>Cluster Halo Rings</span>
                </label>
                <label class="inline-flex items-center gap-1.5 cursor-pointer font-semibold">
                  <input type="checkbox" id="dash-chk-dealers" checked onchange="toggleDashMapLayer('dealers', this.checked)" class="rounded text-emerald-600" />
                  <span>KML Dealer Codes</span>
                </label>
              </div>
              <span class="text-slate-400">Map_KML.kml (65 Dealers) • Scroll/drag to zoom &amp; pan</span>
            </div>
          </div>

          <!-- Right 4 Cols: Selected Outlet Inspector + Stacked Product Win/Lose + Province Leaderboard -->
          <div class="lg:col-span-4 space-y-4">

            <!-- Selected Outlet Live Inspector Card -->
            <div class="rounded-2xl border border-slate-200 bg-white overflow-hidden shadow-xs">
              <div class="bg-[#0d6832] text-white px-3.5 py-2.5 flex items-center justify-between">
                <div class="flex items-center gap-2">
                  <span>📍</span>
                  <span class="text-xs font-bold">Outlet Geo-Inspector</span>
                </div>
                <span class="text-[10px] text-emerald-100">Click map bubble or table row</span>
              </div>
              <div id="dash-outlet-inspector" class="p-3.5"></div>
            </div>

            <!-- Stacked Horizontal Win / Tie / Lose Distribution by Product -->
            <div class="rounded-2xl border border-slate-200 bg-white overflow-hidden shadow-xs">
              <div class="bg-slate-900 text-white px-3.5 py-2.5 flex items-center justify-between">
                <span class="text-xs font-bold">Product Win / Lose Share (%)</span>
                <span class="text-[10px] text-slate-300">Filtered Outlets</span>
              </div>
              <div id="dash-product-bars" class="p-3.5 space-y-3"></div>
            </div>

            <!-- Province Win / Lose Leaderboard (Click to Filter Province) -->
            <div class="rounded-2xl border border-slate-200 bg-white overflow-hidden shadow-xs">
              <div class="bg-[#0d6832] text-white px-3.5 py-2.5 flex items-center justify-between">
                <span class="text-xs font-bold">Province Win / Lose Leaderboard</span>
                <span class="text-[10px] text-emerald-100">Click row to filter</span>
              </div>
              <div class="max-h-[265px] overflow-y-auto">
                <table class="w-full border-collapse text-[11px]">
                  <thead class="sticky top-0 bg-slate-100 text-slate-700 font-bold border-b border-slate-200 z-10">
                    <tr>
                      <th class="py-1.5 px-2.5 text-left">Province</th>
                      <th class="py-1.5 px-1 text-center text-emerald-700">W</th>
                      <th class="py-1.5 px-1 text-center text-rose-700">L</th>
                      <th class="py-1.5 px-1 text-center text-amber-700">T</th>
                      <th class="py-1.5 px-2 text-center">Win Rate</th>
                    </tr>
                  </thead>
                  <tbody id="dash-province-tbody"></tbody>
                </table>
              </div>
            </div>

          </div>
        </div>

        <!-- 5. Bottom Interactive Outlet Win / Lose Data Table -->
        <div class="rounded-2xl border border-slate-200 bg-white overflow-hidden shadow-xs">
          <div class="bg-slate-900 text-white px-4 py-3 flex flex-wrap items-center justify-between gap-2">
            <div class="flex items-center gap-2">
              <span class="text-xs sm:text-sm font-bold">Mapped Outlets — Head-to-Head Product Win / Lose Matrix</span>
              <span id="dash-table-count-badge" class="px-2 py-0.5 rounded-full text-[10px] font-bold bg-emerald-500/20 text-emerald-300 border border-emerald-500/30">
                34 Outlets
              </span>
            </div>
            <span class="text-[11px] text-slate-300">Click any outlet row to focus &amp; inspect on the Cambodia KML map</span>
          </div>

          <div class="max-h-[360px] overflow-y-auto overflow-x-auto">
            <table class="w-full border-collapse text-xs">
              <thead class="sticky top-0 bg-slate-100 text-slate-700 text-[10px] font-bold border-b border-slate-200 z-10">
                <tr>
                  <th class="py-2 px-2 text-center">#</th>
                  <th class="py-2 px-2.5 text-left">Outlet Name</th>
                  <th class="py-2 px-2 text-center">Region / Dealer</th>
                  <th class="py-2 px-2 text-center">Province</th>
                  <th class="py-2 px-2 text-center">GPS (Lat, Lon)</th>
                  <th class="py-2 px-2 text-center">CB LITE<br/><span class="font-normal text-slate-400">vs GB SNOW</span></th>
                  <th class="py-2 px-2 text-center">CAMBODIA WATER 500ml<br/><span class="font-normal text-slate-400">vs Vital 500mL</span></th>
                  <th class="py-2 px-2 text-center">EXPREZ Can<br/><span class="font-normal text-slate-400">vs Idol Can 330ml</span></th>
                  <th class="py-2 px-2 text-center">WURKZ<br/><span class="font-normal text-slate-400">vs Boostrong</span></th>
                  <th class="py-2 px-1.5 text-center text-emerald-700">Wins</th>
                  <th class="py-2 px-1.5 text-center text-rose-700">Loses</th>
                  <th class="py-2 px-2 text-center">Overall Result</th>
                </tr>
              </thead>
              <tbody id="dash-outlet-tbody"></tbody>
            </table>
          </div>
        </div>

      </div>
    </section>"""


NEW_MAP_DASHBOARD_JS = """    // ==================== VIEW 4: INTERACTIVE KML MAP DASHBOARD CONTROLLER ====================
    const KML_REGION_TINTS = {
      R1: "#f0fdf4",
      R2: "#f8fafc",
      R3: "#f0f9ff",
      R4: "#fefce8",
      R5: "#faf5ff",
      R6: "#fff7ed",
      R7: "#f0fdfa",
      R8: "#fdf2f8"
    };

    const PRODUCT_CATEGORIES_MAP = [
      { idx: 0, cat: "BEER",     label: "CB LITE (vs GB SNOW)" },
      { idx: 1, cat: "WATER",    label: "CAMBODIA WATER 500ml (vs Vital)" },
      { idx: 2, cat: "BEVERAGE", label: "EXPREZ Can (vs Idol Can 330ml)" },
      { idx: 3, cat: "BEVERAGE", label: "WURKZ (vs Boostrong)" }
    ];

    let dashState = {
      source: "template",
      region: "ALL",
      dealer: "ALL",
      province: "ALL",
      category: "ALL",
      productFilter: "all", // 'all' or 0, 1, 2, 3
      resultFilter: "ALL",
      search: "",
      selectedOutletIdx: 0,
      hoveredOutletIdx: -1,
      zoom: 1.0,
      panX: 0.0,
      panY: 0.0,
      showHalos: true,
      showDealerLabels: true,
      renderedBubbles: []
    };

    function kmlPointInFlatRing(lon, lat, flat, scale = 1000) {
      let inside = false;
      const n = flat.length >> 1;
      for (let i = 0, j = n - 1; i < n; j = i++) {
        const xi = flat[i * 2] / scale, yi = flat[i * 2 + 1] / scale;
        const xj = flat[j * 2] / scale, yj = flat[j * 2 + 1] / scale;
        if (((yi > lat) !== (yj > lat)) && (lon < (xj - xi) * (lat - yi) / ((yj - yi) || 1e-12) + xi)) {
          inside = !inside;
        }
      }
      return inside;
    }

    function kmlRingCentroid(flat, scale = 1000) {
      let a = 0, cx = 0, cy = 0;
      const n = (flat.length >> 1) - 1;
      for (let i = 0; i < n; i++) {
        const x0 = flat[i * 2] / scale, y0 = flat[i * 2 + 1] / scale;
        const x1 = flat[(i + 1) * 2] / scale, y1 = flat[(i + 1) * 2 + 1] / scale;
        const cr = x0 * y1 - x1 * y0;
        a += cr;
        cx += (x0 + x1) * cr;
        cy += (y0 + y1) * cr;
      }
      a *= 0.5;
      if (Math.abs(a) < 1e-12) return [flat[0] / scale, flat[1] / scale, 0];
      return [cx / (6 * a), cy / (6 * a), Math.abs(a)];
    }

    function detectKmlDealerAndRegion(lon, lat) {
      const sc = KML_TERRITORIES.scale || 1000;
      let best = null, bestArea = Infinity;
      KML_TERRITORIES.dealers.forEach(([dlr, reg, provs, rings]) => {
        rings.forEach(flat => {
          if (kmlPointInFlatRing(lon, lat, flat, sc)) {
            const area = kmlRingCentroid(flat, sc)[2];
            if (area < bestArea) {
              bestArea = area;
              best = { dealer: dlr, region: reg, provinces: provs };
            }
          }
        });
      });
      if (best) return best;
      // Fallback: nearest dealer centroid
      let near = { dealer: "PTM6", region: "R1", provinces: ["Phnom Penh"] }, bestD = Infinity;
      KML_TERRITORIES.dealers.forEach(([dlr, reg, provs, rings]) => {
        const [cx, cy] = kmlRingCentroid(rings[0], sc);
        const d = (cx - lon) * (cx - lon) + (cy - lat) * (cy - lat);
        if (d < bestD) { bestD = d; near = { dealer: dlr, region: reg, provinces: provs }; }
      });
      return near;
    }

    function enrichOutletsWithKml(outlets) {
      return outlets.map((o, idx) => {
        if (!o._kmlTagged) {
          const info = detectKmlDealerAndRegion(o.lon, o.lat);
          o.dealer = o.dealer || info.dealer;
          o.region = o.region || info.region;
          o._kmlTagged = true;
        }
        return {
          ...o,
          _idx: idx,
          _res: computeOutletResult(o.pairs, dashState.productFilter)
        };
      });
    }

    function populateDashCascadingDropdowns() {
      const dSel = document.getElementById("dash-dealer-sel");
      const pSel = document.getElementById("dash-province-sel");
      const prodSel = document.getElementById("dash-prod-sel");

      // Dealers filtered by Region
      const dealers = KML_TERRITORIES.dealers
        .filter(([, reg]) => dashState.region === "ALL" || reg === dashState.region)
        .map(([dlr, reg]) => ({ dlr, reg }))
        .sort((a, b) => a.dlr.localeCompare(b.dlr));

      if (dSel) {
        dSel.innerHTML = `<option value="ALL">All Dealers (${dealers.length})</option>` +
          dealers.map(d => `<option value="${escapeAttr(d.dlr)}">${escapeAttr(d.dlr)} (${escapeAttr(d.reg)})</option>`).join("");
        if (dealers.some(d => d.dlr === dashState.dealer)) dSel.value = dashState.dealer;
        else { dashState.dealer = "ALL"; dSel.value = "ALL"; }
      }

      // Provinces filtered by Region & Dealer
      const provSet = new Set();
      KML_TERRITORIES.dealers.forEach(([dlr, reg, provs]) => {
        if (dashState.region !== "ALL" && reg !== dashState.region) return;
        if (dashState.dealer !== "ALL" && dlr !== dashState.dealer) return;
        provs.forEach(p => provSet.add(p));
      });
      const provList = provSet.size ? [...provSet].sort() : KML_TERRITORIES.provinces.map(p => p[0]).sort();

      if (pSel) {
        pSel.innerHTML = `<option value="ALL">All Provinces (${provList.length})</option>` +
          provList.map(n => `<option value="${escapeAttr(n)}">${escapeAttr(n)}</option>`).join("");
        if (provList.includes(dashState.province)) pSel.value = dashState.province;
        else { dashState.province = "ALL"; pSel.value = "ALL"; }
      }

      // Products filtered by Category Product
      const matchingProds = PRODUCT_CATEGORIES_MAP.filter(p => dashState.category === "ALL" || p.cat === dashState.category);
      if (prodSel) {
        prodSel.innerHTML = `<option value="all">${dashState.category === "ALL" ? "All 4 Key Products" : `All ${dashState.category} Products`}</option>` +
          matchingProds.map(p => `<option value="${p.idx}">${escapeAttr(p.label)}</option>`).join("");
        if (dashState.productFilter !== "all" && matchingProds.some(p => String(p.idx) === String(dashState.productFilter))) {
          prodSel.value = String(dashState.productFilter);
        } else {
          dashState.productFilter = "all";
          prodSel.value = "all";
        }
      }
    }

    function fitDashMapToSelection() {
      const sc = KML_TERRITORIES.scale || 1000;
      const W = 1600, H = 1375;
      if (dashState.region === "ALL" && dashState.dealer === "ALL" && dashState.province === "ALL") {
        dashState.zoom = 1.0;
        dashState.panX = 0;
        dashState.panY = 0;
        return;
      }

      let minLon = Infinity, maxLon = -Infinity, minLat = Infinity, maxLat = -Infinity;
      const expandFlat = flat => {
        for (let i = 0; i < flat.length; i += 2) {
          const x = flat[i] / sc, y = flat[i + 1] / sc;
          if (x < minLon) minLon = x;
          if (x > maxLon) maxLon = x;
          if (y < minLat) minLat = y;
          if (y > maxLat) maxLat = y;
        }
      };

      if (dashState.dealer !== "ALL") {
        KML_TERRITORIES.dealers.forEach(([dlr, , , rings]) => {
          if (dlr === dashState.dealer) rings.forEach(expandFlat);
        });
      } else if (dashState.province !== "ALL") {
        KML_TERRITORIES.provinces.forEach(([pname, rings]) => {
          if (pname === dashState.province) rings.forEach(expandFlat);
        });
      } else if (dashState.region !== "ALL") {
        KML_TERRITORIES.dealers.forEach(([, reg, , rings]) => {
          if (reg === dashState.region) rings.forEach(expandFlat);
        });
      }

      if (!isFinite(minLon) || maxLon <= minLon) return;
      const cxLon = (minLon + maxLon) / 2;
      const cyLat = (minLat + maxLat) / 2;
      const spanX = ((maxLon - minLon) / (MAP_LON1 - MAP_LON0)) * W;
      const spanY = ((maxLat - minLat) / (MAP_LAT1 - MAP_LAT0)) * H;
      const zx = (W * 0.72) / Math.max(spanX, 120);
      const zy = (H * 0.72) / Math.max(spanY, 120);
      dashState.zoom = Math.min(3.6, Math.max(1.15, Math.min(zx, zy)));
      const bx = ((cxLon - MAP_LON0) / (MAP_LON1 - MAP_LON0)) * W;
      const by = ((MAP_LAT1 - cyLat) / (MAP_LAT1 - MAP_LAT0)) * H;
      dashState.panX = W / 2 - bx;
      dashState.panY = H / 2 - by;
    }

    function initMapDashboardTab() {
      populateDashCascadingDropdowns();
      const ssel = document.getElementById("dash-source-sel");
      if (ssel) ssel.value = dashState.source;
      bindDashMapCanvasEvents();
      refreshMapDashboard();
    }

    function getDashReportData() {
      if (dashState.source === "template") return getTemplateSampleReportData();
      const live = computeLiveReportData("ALL");
      return live || getTemplateSampleReportData();
    }

    function getDashFilteredOutlets(data) {
      const raw = enrichOutletsWithKml(getActiveMapOutlets(data));
      return raw.filter(o => {
        if (dashState.region !== "ALL" && o.region !== dashState.region) return false;
        if (dashState.dealer !== "ALL" && o.dealer !== dashState.dealer) return false;
        if (dashState.province !== "ALL" && o.province !== dashState.province) return false;
        if (dashState.resultFilter !== "ALL" && o._res !== dashState.resultFilter) return false;
        if (dashState.search) {
          const q = dashState.search.toLowerCase();
          const hay = `${o.name} ${o.province} ${o.dealer} ${o.region} ${o.type}`.toLowerCase();
          if (!hay.includes(q)) return false;
        }
        return true;
      });
    }

    function onDashSourceChange(val) {
      dashState.source = val;
      dashState.selectedOutletIdx = 0;
      refreshMapDashboard();
      haptic("light");
    }

    function onDashRegionChange(val) {
      dashState.region = val;
      dashState.dealer = "ALL";
      dashState.province = "ALL";
      populateDashCascadingDropdowns();
      fitDashMapToSelection();
      refreshMapDashboard();
      haptic("light");
    }

    function onDashDealerChange(val) {
      dashState.dealer = val;
      if (val !== "ALL") {
        const hit = KML_TERRITORIES.dealers.find(([d]) => d === val);
        if (hit && dashState.region === "ALL") {
          dashState.region = hit[1];
          const rSel = document.getElementById("dash-region-sel");
          if (rSel) rSel.value = dashState.region;
        }
      }
      populateDashCascadingDropdowns();
      fitDashMapToSelection();
      refreshMapDashboard();
      haptic("light");
    }

    function onDashProvinceChange(val) {
      dashState.province = val;
      const pSel = document.getElementById("dash-province-sel");
      if (pSel) pSel.value = val;
      fitDashMapToSelection();
      refreshMapDashboard();
      haptic("light");
    }

    function onDashCategoryChange(val) {
      dashState.category = val;
      if (val === "BEER") dashState.productFilter = 0;
      else if (val === "WATER") dashState.productFilter = 1;
      else dashState.productFilter = "all";
      populateDashCascadingDropdowns();
      refreshMapDashboard();
      haptic("light");
    }

    function onDashProductDropdownChange(val) {
      dashState.productFilter = val === "all" ? "all" : Number(val);
      if (val !== "all") {
        const meta = PRODUCT_CATEGORIES_MAP.find(p => String(p.idx) === String(val));
        if (meta) {
          dashState.category = meta.cat;
          const cSel = document.getElementById("dash-cat-sel");
          if (cSel) cSel.value = meta.cat;
        }
      }
      refreshMapDashboard();
      haptic("light");
    }

    function onDashResultChange(val) {
      dashState.resultFilter = val;
      refreshMapDashboard();
      haptic("light");
    }

    function onDashSearchInput(val) {
      dashState.search = val.trim();
      refreshMapDashboard();
    }

    function setDashProductFilter(pf) {
      dashState.productFilter = pf;
      if (pf === "all") {
        dashState.category = "ALL";
      } else {
        const meta = PRODUCT_CATEGORIES_MAP.find(p => String(p.idx) === String(pf));
        dashState.category = meta ? meta.cat : "ALL";
      }
      const cSel = document.getElementById("dash-cat-sel");
      if (cSel) cSel.value = dashState.category;
      populateDashCascadingDropdowns();
      const prodSel = document.getElementById("dash-prod-sel");
      if (prodSel) prodSel.value = String(pf);
      refreshMapDashboard();
      haptic("light");
    }

    function resetDashboardMapFilters() {
      dashState.region = "ALL";
      dashState.dealer = "ALL";
      dashState.province = "ALL";
      dashState.category = "ALL";
      dashState.productFilter = "all";
      dashState.resultFilter = "ALL";
      dashState.search = "";
      dashState.zoom = 1.0;
      dashState.panX = 0;
      dashState.panY = 0;
      ["dash-region-sel", "dash-cat-sel", "dash-result-sel"].forEach(id => {
        const el = document.getElementById(id);
        if (el) el.value = "ALL";
      });
      const sInp = document.getElementById("dash-search-inp");
      if (sInp) sInp.value = "";
      populateDashCascadingDropdowns();
      refreshMapDashboard();
      showToast("↺ Map Dashboard filters & zoom reset");
    }

    function zoomDashMap(factor) {
      const next = Math.min(4.5, Math.max(1.0, dashState.zoom * factor));
      dashState.zoom = next;
      if (next === 1.0) { dashState.panX = 0; dashState.panY = 0; }
      drawInteractiveDashboardMap();
    }

    function toggleDashMapLayer(layer, checked) {
      if (layer === "halos") dashState.showHalos = checked;
      if (layer === "dealers") dashState.showDealerLabels = checked;
      drawInteractiveDashboardMap();
    }

    function selectDashOutlet(idx, focusOnMap = false) {
      dashState.selectedOutletIdx = idx;
      const data = getDashReportData();
      const allOutlets = enrichOutletsWithKml(getActiveMapOutlets(data));
      const target = allOutlets[idx];
      if (target && focusOnMap) {
        const W = 1600, H = 1375;
        const ox = ((target.lon - MAP_LON0) / (MAP_LON1 - MAP_LON0)) * W;
        const oy = ((MAP_LAT1 - target.lat) / (MAP_LAT1 - MAP_LAT0)) * H;
        dashState.zoom = Math.max(dashState.zoom, 2.3);
        dashState.panX = W / 2 - ox;
        dashState.panY = H / 2 - oy;
      }
      refreshMapDashboard();
      haptic("light");
    }

    function refreshMapDashboard() {
      const data = getDashReportData();
      const allOutlets = enrichOutletsWithKml(getActiveMapOutlets(data));
      const filtered = getDashFilteredOutlets(data);

      const badge = document.getElementById("dash-map-region-badge");
      if (badge) {
        const scope = dashState.dealer !== "ALL"
          ? `${dashState.region}-${dashState.dealer}`
          : (dashState.region !== "ALL" ? dashState.region : "Map_KML.kml • 65 Dealers");
        badge.textContent = `${scope} • ${filtered.length} / ${allOutlets.length} Outlets`;
      }

      renderDashMatchupCards(data, allOutlets);
      renderDashKpiCards(filtered);
      renderDashOutletInspector(data, allOutlets, filtered);
      renderDashProductBars(filtered);
      renderDashProvinceLeaderboard(allOutlets);
      renderDashOutletTable(filtered);
      drawInteractiveDashboardMap();
    }

    function renderDashMatchupCards(data, allOutlets) {
      const el = document.getElementById("dash-matchup-cards");
      if (!el) return;

      const allRes = allOutlets.map(o => computeOutletResult(o.pairs, "all"));
      const allW = allRes.filter(r => r === "Win").length;
      const allL = allRes.filter(r => r === "Lose").length;
      const allT = allRes.filter(r => r === "Tie").length;
      const allPct = (allW + allL + allT) > 0 ? Math.round((allW / (allW + allL + allT)) * 100) : 0;
      const isAllActive = dashState.productFilter === "all";

      let html = `
        <div onclick="setDashProductFilter('all')"
          class="tap-spring rounded-2xl p-3.5 border-2 cursor-pointer transition-all ${
            isAllActive ? 'border-[#0d6832] bg-emerald-50/70 shadow-md' : 'border-slate-200 bg-white hover:border-emerald-300'
          }">
          <div class="flex items-center justify-between gap-1 mb-1.5">
            <span class="text-[10px] font-extrabold uppercase tracking-wider text-emerald-800 bg-emerald-100 px-2 py-0.5 rounded-full">All 4 Products</span>
            <span class="text-[11px] font-extrabold text-slate-700">${allPct}% Win</span>
          </div>
          <div class="text-xs font-extrabold text-slate-900 mb-1">Combined Portfolio</div>
          <div class="text-[11px] text-slate-500 mb-2">CB LITE • WATER • EXPREZ • WURKZ</div>
          <div class="flex items-center justify-between text-[11px] font-bold pt-1.5 border-t border-slate-100">
            <span class="text-emerald-700">W: ${allW}</span>
            <span class="text-rose-700">L: ${allL}</span>
            <span class="text-amber-700">T: ${allT}</span>
          </div>
        </div>
      `;

      MAP_MATCHUPS.forEach((m, idx) => {
        const c = data.comparisons[idx] || { ownMove: m.tOwnMove, compMove: m.tCompMove, comp: m.comp, win: m.tCompWin };
        const vals = allOutlets.map(o => o.pairs[idx]);
        const w = vals.filter(v => v === "W").length;
        const l = vals.filter(v => v === "L").length;
        const t = vals.filter(v => v === "T").length;
        const pct = (w + l + t) > 0 ? Math.round((w / (w + l + t)) * 100) : 0;
        const ownLeads = (c.ownMove ?? 0) > (c.compMove ?? 0);
        const active = String(dashState.productFilter) === String(idx);

        html += `
          <div onclick="setDashProductFilter(${active ? "'all'" : idx})"
            class="tap-spring rounded-2xl p-3.5 border-2 cursor-pointer transition-all ${
              active ? 'border-[#0d6832] bg-emerald-50/70 shadow-md' : 'border-slate-200 bg-white hover:border-emerald-300'
            }">
            <div class="flex items-center justify-between gap-1 mb-1.5">
              <span class="px-2 py-0.5 rounded-full text-[10px] font-extrabold ${
                ownLeads ? 'bg-emerald-100 text-emerald-800' : 'bg-rose-100 text-rose-800'
              }">
                ${ownLeads ? '● CMFB WIN' : '● COMP LEAD'} (${c.ownMove} : ${c.compMove})
              </span>
              <span class="text-[10px] font-bold text-slate-500">Comp Win: ${c.win}</span>
            </div>
            <div class="text-xs font-extrabold text-[#0d6832] truncate">${escapeAttr(m.own)}</div>
            <div class="text-[11px] text-slate-500 mb-2 truncate">vs <strong>${escapeAttr(c.comp)}</strong></div>
            <div class="flex items-center justify-between text-[11px] font-bold pt-1.5 border-t border-slate-100">
              <span class="text-emerald-700">W: ${w}</span>
              <span class="text-rose-700">L: ${l}</span>
              <span class="text-amber-700">T: ${t}</span>
              <span class="text-slate-800">${pct}%</span>
            </div>
          </div>
        `;
      });

      el.innerHTML = html;
    }

    function renderDashKpiCards(filtered) {
      const el = document.getElementById("dash-kpi-cards");
      if (!el) return;
      const nWin = filtered.filter(o => o._res === "Win").length;
      const nLose = filtered.filter(o => o._res === "Lose").length;
      const nTie = filtered.filter(o => o._res === "Tie").length;
      const nMapped = nWin + nLose + nTie;
      const winPct = nMapped > 0 ? Math.round((nWin / nMapped) * 100) : 0;
      const losePct = nMapped > 0 ? Math.round((nLose / nMapped) * 100) : 0;
      const tiePct = nMapped > 0 ? Math.round((nTie / nMapped) * 100) : 0;

      el.innerHTML = `
        <div class="rounded-2xl p-4 border border-slate-200 bg-white shadow-xs">
          <div class="text-[11px] font-bold text-slate-400 uppercase">Outlets Mapped</div>
          <div class="text-2xl sm:text-3xl font-extrabold text-slate-900 my-1">${nMapped}</div>
          <div class="w-full bg-slate-100 h-1.5 rounded-full overflow-hidden"><div class="bg-slate-800 h-1.5 rounded-full" style="width: 100%"></div></div>
          <div class="text-[11px] text-slate-500 mt-1.5 font-medium">GPS + KML Territory Matched</div>
        </div>
        <div onclick="onDashResultChange(dashState.resultFilter === 'Win' ? 'ALL' : 'Win'); document.getElementById('dash-result-sel').value = dashState.resultFilter;"
          class="tap-spring rounded-2xl p-4 border border-emerald-200 bg-emerald-50/40 shadow-xs cursor-pointer">
          <div class="flex items-center justify-between"><span class="text-[11px] font-bold text-emerald-800 uppercase">Win Outlets</span><span class="text-[11px] font-extrabold text-emerald-700 bg-emerald-100 px-2 py-0.5 rounded-full">${winPct}%</span></div>
          <div class="text-2xl sm:text-3xl font-extrabold text-[#0b8043] my-1">${nWin}</div>
          <div class="w-full bg-emerald-100 h-1.5 rounded-full overflow-hidden"><div class="bg-[#0b8043] h-1.5 rounded-full" style="width: ${winPct}%"></div></div>
          <div class="text-[11px] text-emerald-800/80 mt-1.5 font-medium">CMFB movement leads</div>
        </div>
        <div onclick="onDashResultChange(dashState.resultFilter === 'Lose' ? 'ALL' : 'Lose'); document.getElementById('dash-result-sel').value = dashState.resultFilter;"
          class="tap-spring rounded-2xl p-4 border border-rose-200 bg-rose-50/40 shadow-xs cursor-pointer">
          <div class="flex items-center justify-between"><span class="text-[11px] font-bold text-rose-800 uppercase">Lose Outlets</span><span class="text-[11px] font-extrabold text-rose-700 bg-rose-100 px-2 py-0.5 rounded-full">${losePct}%</span></div>
          <div class="text-2xl sm:text-3xl font-extrabold text-[#c62828] my-1">${nLose}</div>
          <div class="w-full bg-rose-100 h-1.5 rounded-full overflow-hidden"><div class="bg-[#c62828] h-1.5 rounded-full" style="width: ${losePct}%"></div></div>
          <div class="text-[11px] text-rose-800/80 mt-1.5 font-medium">Competitor movement leads</div>
        </div>
        <div onclick="onDashResultChange(dashState.resultFilter === 'Tie' ? 'ALL' : 'Tie'); document.getElementById('dash-result-sel').value = dashState.resultFilter;"
          class="tap-spring rounded-2xl p-4 border border-amber-200 bg-amber-50/40 shadow-xs cursor-pointer">
          <div class="flex items-center justify-between"><span class="text-[11px] font-bold text-amber-800 uppercase">Tie Outlets</span><span class="text-[11px] font-extrabold text-amber-800 bg-amber-100 px-2 py-0.5 rounded-full">${tiePct}%</span></div>
          <div class="text-2xl sm:text-3xl font-extrabold text-[#b7791f] my-1">${nTie}</div>
          <div class="w-full bg-amber-100 h-1.5 rounded-full overflow-hidden"><div class="bg-[#f5b400] h-1.5 rounded-full" style="width: ${tiePct}%"></div></div>
          <div class="text-[11px] text-amber-800/80 mt-1.5 font-medium">Equal movement score</div>
        </div>
        <div class="rounded-2xl p-4 border border-slate-200 bg-gradient-to-br from-emerald-900 to-[#0d6832] text-white shadow-xs col-span-2 sm:col-span-1">
          <div class="text-[11px] font-bold text-emerald-200 uppercase">CMFB Win Rate</div>
          <div class="text-2xl sm:text-3xl font-extrabold text-white my-1">${winPct}%</div>
          <div class="w-full bg-emerald-950/60 h-1.5 rounded-full overflow-hidden"><div class="bg-emerald-300 h-1.5 rounded-full" style="width: ${winPct}%"></div></div>
          <div class="text-[11px] text-emerald-100 mt-1.5 font-medium">Strongest: WURKZ &amp; EXPREZ Can</div>
        </div>
      `;
    }

    function renderDashOutletInspector(data, allOutlets, filtered) {
      const el = document.getElementById("dash-outlet-inspector");
      if (!el) return;
      const o = allOutlets[dashState.selectedOutletIdx] || filtered[0] || allOutlets[0];
      if (!o) {
        el.innerHTML = `<div class="text-xs text-slate-400 text-center py-4">No outlet selected</div>`;
        return;
      }
      const res = computeOutletResult(o.pairs, dashState.productFilter);
      const resBadge = res === "Win"
        ? `<span class="px-2.5 py-1 rounded-full text-xs font-extrabold bg-[#d6f0de] text-[#0b8043]">● WIN</span>`
        : res === "Lose"
          ? `<span class="px-2.5 py-1 rounded-full text-xs font-extrabold bg-[#f9d9d9] text-[#c62828]">● LOSE</span>`
          : `<span class="px-2.5 py-1 rounded-full text-xs font-extrabold bg-[#fdf0c8] text-[#b7791f]">● TIE</span>`;

      const pairRows = MAP_MATCHUPS.map((m, i) => {
        const v = o.pairs[i];
        const c = data.comparisons[i] || { ownMove: m.tOwnMove, compMove: m.tCompMove, comp: m.comp };
        const pill = v === "W"
          ? `<span class="px-2 py-0.5 rounded bg-[#d6f0de] text-[#0b8043] font-extrabold text-[10px]">WIN (W)</span>`
          : v === "L"
            ? `<span class="px-2 py-0.5 rounded bg-[#f9d9d9] text-[#c62828] font-extrabold text-[10px]">LOSE (L)</span>`
            : v === "T"
              ? `<span class="px-2 py-0.5 rounded bg-[#fdf0c8] text-[#b7791f] font-extrabold text-[10px]">TIE (T)</span>`
              : `<span class="text-slate-400 text-[10px]">No Data</span>`;
        return `
          <div class="flex items-center justify-between gap-2 py-1.5 border-b border-slate-100 last:border-b-0 text-xs">
            <div>
              <div class="font-bold text-slate-800">${escapeAttr(m.own)}</div>
              <div class="text-[10px] text-slate-500">vs ${escapeAttr(c.comp)} (Report Move ${c.ownMove}:${c.compMove})</div>
            </div>
            ${pill}
          </div>
        `;
      }).join("");

      el.innerHTML = `
        <div class="flex items-start justify-between gap-2 pb-2.5 mb-2.5 border-b border-slate-100">
          <div>
            <div class="text-sm font-extrabold text-slate-900">${escapeAttr(o.name)}</div>
            <div class="text-[11px] text-slate-500 mt-0.5">
              <span class="px-1.5 py-0.5 rounded bg-slate-100 font-bold text-slate-800">${escapeAttr(o.region)}-${escapeAttr(o.dealer)}</span> •
              <span class="font-semibold text-emerald-700">${escapeAttr(o.province)}</span> • ${escapeAttr(o.type)}
            </div>
            <div class="text-[10px] font-mono text-slate-400 mt-0.5">
              GPS: ${o.lat.toFixed(5)}, ${o.lon.toFixed(5)}
            </div>
          </div>
          ${resBadge}
        </div>
        <div class="space-y-0.5">${pairRows}</div>
      `;
    }

    function renderDashProductBars(filtered) {
      const el = document.getElementById("dash-product-bars");
      if (!el) return;

      el.innerHTML = MAP_MATCHUPS.map((m, i) => {
        const vals = filtered.map(o => o.pairs[i]);
        const w = vals.filter(v => v === "W").length;
        const l = vals.filter(v => v === "L").length;
        const t = vals.filter(v => v === "T").length;
        const tot = w + l + t || 1;
        const wPct = Math.round((w / tot) * 100);
        const tPct = Math.round((t / tot) * 100);
        const lPct = Math.max(0, 100 - wPct - tPct);
        return `
          <div onclick="setDashProductFilter(${String(dashState.productFilter) === String(i) ? "'all'" : i})"
            class="cursor-pointer group">
            <div class="flex items-center justify-between text-[11px] mb-1">
              <span class="font-bold text-slate-800 group-hover:text-emerald-700">${escapeAttr(m.own)} <span class="font-normal text-slate-400">vs ${escapeAttr(m.comp)}</span></span>
              <span class="font-extrabold text-emerald-700">${wPct}% W</span>
            </div>
            <div class="w-full h-3 rounded-full bg-slate-100 overflow-hidden flex">
              <div class="bg-[#2ea043] h-full transition-all" style="width:${wPct}%" title="Win: ${w}"></div>
              <div class="bg-[#f5b400] h-full transition-all" style="width:${tPct}%" title="Tie: ${t}"></div>
              <div class="bg-[#c0392b] h-full transition-all" style="width:${lPct}%" title="Lose: ${l}"></div>
            </div>
            <div class="flex justify-between text-[10px] text-slate-500 mt-0.5">
              <span class="text-emerald-700 font-semibold">Win: ${w}</span>
              <span class="text-amber-700 font-semibold">Tie: ${t}</span>
              <span class="text-rose-700 font-semibold">Lose: ${l}</span>
            </div>
          </div>
        `;
      }).join("");
    }

    function renderDashProvinceLeaderboard(allOutlets) {
      const tbody = document.getElementById("dash-province-tbody");
      if (!tbody) return;
      const stats = KML_TERRITORIES.provinces.map(([pName]) => {
        let w = 0, l = 0, t = 0;
        allOutlets.forEach(o => {
          if (dashState.region !== "ALL" && o.region !== dashState.region) return;
          if (dashState.dealer !== "ALL" && o.dealer !== dashState.dealer) return;
          if (o.province === pName) {
            const r = computeOutletResult(o.pairs, dashState.productFilter);
            if (r === "Win") w++;
            else if (r === "Lose") l++;
            else if (r === "Tie") t++;
          }
        });
        return { name: pName, w, l, t, tot: w + l + t };
      }).sort((a, b) => (b.tot - a.tot) || a.name.localeCompare(b.name));

      tbody.innerHTML = stats.map(p => {
        const pct = p.tot > 0 ? Math.round((p.w / p.tot) * 100) : 0;
        const active = dashState.province === p.name;
        return `
          <tr onclick="onDashProvinceChange('${p.name === dashState.province ? 'ALL' : escapeAttr(p.name)}')"
            class="border-b border-slate-100 cursor-pointer transition-colors ${
              active ? 'bg-emerald-50 font-bold' : 'hover:bg-slate-50'
            } ${p.tot === 0 ? 'opacity-45' : ''}">
            <td class="py-1.5 px-2.5 text-slate-800">${escapeAttr(p.name)}</td>
            <td class="py-1.5 px-1 text-center font-bold text-emerald-700">${p.w}</td>
            <td class="py-1.5 px-1 text-center font-bold text-rose-700">${p.l}</td>
            <td class="py-1.5 px-1 text-center font-bold text-amber-700">${p.t}</td>
            <td class="py-1.5 px-2">
              <div class="w-14 mx-auto h-4 bg-slate-100 rounded relative overflow-hidden flex items-center justify-center">
                <div class="absolute inset-y-0 left-0 bg-[#5CB874]" style="width:${pct}%;"></div>
                <span class="relative z-10 text-[9.5px] font-bold text-slate-900">${pct}%</span>
              </div>
            </td>
          </tr>
        `;
      }).join("");
    }

    function renderDashOutletTable(filtered) {
      const tbody = document.getElementById("dash-outlet-tbody");
      const badge = document.getElementById("dash-table-count-badge");
      if (badge) badge.textContent = `${filtered.length} Outlets`;
      if (!tbody) return;

      const cellBadge = v => {
        if (v === "W") return `<span class="inline-block w-6 py-0.5 rounded bg-[#d6f0de] text-[#0b8043] font-extrabold text-[10px]">W</span>`;
        if (v === "L") return `<span class="inline-block w-6 py-0.5 rounded bg-[#f9d9d9] text-[#c62828] font-extrabold text-[10px]">L</span>`;
        if (v === "T") return `<span class="inline-block w-6 py-0.5 rounded bg-[#fdf0c8] text-[#b7791f] font-extrabold text-[10px]">T</span>`;
        return `<span class="text-slate-400">—</span>`;
      };

      const resPill = r => {
        if (r === "Win") return `<span class="px-2.5 py-0.5 rounded-full bg-[#d6f0de] text-[#0b8043] font-extrabold text-[10px]">● WIN</span>`;
        if (r === "Lose") return `<span class="px-2.5 py-0.5 rounded-full bg-[#f9d9d9] text-[#c62828] font-extrabold text-[10px]">● LOSE</span>`;
        if (r === "Tie") return `<span class="px-2.5 py-0.5 rounded-full bg-[#fdf0c8] text-[#b7791f] font-extrabold text-[10px]">● TIE</span>`;
        return `<span class="text-slate-400">No data</span>`;
      };

      tbody.innerHTML = filtered.map((o, i) => {
        const w = o.pairs.filter(v => v === "W").length;
        const l = o.pairs.filter(v => v === "L").length;
        const isSel = o._idx === dashState.selectedOutletIdx;
        return `
          <tr onclick="selectDashOutlet(${o._idx}, true)"
            class="border-b border-slate-100 cursor-pointer transition-colors ${
              isSel ? 'bg-emerald-50/90 font-semibold' : (i % 2 === 1 ? 'bg-slate-50/60 hover:bg-emerald-50/40' : 'hover:bg-emerald-50/40')
            }">
            <td class="py-2 px-2 text-center font-bold text-slate-500">${o._idx + 1}</td>
            <td class="py-2 px-2.5 font-bold text-slate-900 whitespace-nowrap">${escapeAttr(o.name)}</td>
            <td class="py-2 px-2 text-center">
              <span class="px-1.5 py-0.5 rounded bg-slate-100 font-bold text-slate-800 text-[10px]">${escapeAttr(o.region)}-${escapeAttr(o.dealer)}</span>
            </td>
            <td class="py-2 px-2 text-center font-semibold text-emerald-800">${escapeAttr(o.province)}</td>
            <td class="py-2 px-2 text-center font-mono text-[11px] text-slate-500">${o.lat.toFixed(4)}, ${o.lon.toFixed(4)}</td>
            <td class="py-2 px-2 text-center">${cellBadge(o.pairs[0])}</td>
            <td class="py-2 px-2 text-center">${cellBadge(o.pairs[1])}</td>
            <td class="py-2 px-2 text-center">${cellBadge(o.pairs[2])}</td>
            <td class="py-2 px-2 text-center">${cellBadge(o.pairs[3])}</td>
            <td class="py-2 px-1.5 text-center font-extrabold text-[#0b8043]">${w}</td>
            <td class="py-2 px-1.5 text-center font-extrabold text-[#c62828]">${l}</td>
            <td class="py-2 px-2 text-center">${resPill(o._res)}</td>
          </tr>
        `;
      }).join("");
    }

    function drawInteractiveDashboardMap() {
      const canvas = document.getElementById("dash-map-canvas");
      if (!canvas) return;
      const data = getDashReportData();
      const filtered = getDashFilteredOutlets(data);
      const W = canvas.width, H = canvas.height;
      const ctx = canvas.getContext("2d");
      const scale = W / 2048;
      const sc = KML_TERRITORIES.scale || 1000;

      const z = dashState.zoom;
      const px0 = dashState.panX, py0 = dashState.panY;
      const toPx = (lon, lat) => {
        const bx = ((lon - MAP_LON0) / (MAP_LON1 - MAP_LON0)) * W;
        const by = ((MAP_LAT1 - lat) / (MAP_LAT1 - MAP_LAT0)) * H;
        return [
          (bx - W / 2 + px0) * z + W / 2,
          (by - H / 2 + py0) * z + H / 2
        ];
      };

      // Clean light ocean/background
      ctx.fillStyle = "#e8ecf0";
      ctx.fillRect(0, 0, W, H);

      // 1. Cambodia outer silhouette halo (from Map_KML.kml provinces)
      ctx.save();
      ctx.lineJoin = "round";
      ctx.strokeStyle = "#64748b";
      ctx.lineWidth = 8 * scale * Math.sqrt(z);
      KML_TERRITORIES.provinces.forEach(([, rings]) => {
        rings.forEach(flat => {
          ctx.beginPath();
          for (let i = 0; i < flat.length; i += 2) {
            const [x, y] = toPx(flat[i] / sc, flat[i + 1] / sc);
            if (i === 0) ctx.moveTo(x, y); else ctx.lineTo(x, y);
          }
          ctx.closePath();
          ctx.stroke();
        });
      });

      // 2. Official 65 Dealer Territories from Map_KML.kml
      const hasGeoFilter = dashState.region !== "ALL" || dashState.dealer !== "ALL" || dashState.province !== "ALL";
      KML_TERRITORIES.dealers.forEach(([dlr, reg, provs, rings]) => {
        const matchesReg = dashState.region === "ALL" || reg === dashState.region;
        const matchesDlr = dashState.dealer === "ALL" || dlr === dashState.dealer;
        const matchesProv = dashState.province === "ALL" || provs.includes(dashState.province);
        const isHighlighted = hasGeoFilter && matchesReg && matchesDlr && matchesProv;

        ctx.fillStyle = isHighlighted
          ? "#d1fae5"
          : (hasGeoFilter ? "#f8fafc" : (KML_REGION_TINTS[reg] || "#fcfdfe"));
        ctx.strokeStyle = isHighlighted ? "#0d6832" : "#cbd5e1";
        ctx.lineWidth = (isHighlighted ? 3.2 : 1.5) * scale * Math.sqrt(z);

        rings.forEach(flat => {
          ctx.beginPath();
          for (let i = 0; i < flat.length; i += 2) {
            const [x, y] = toPx(flat[i] / sc, flat[i + 1] / sc);
            if (i === 0) ctx.moveTo(x, y); else ctx.lineTo(x, y);
          }
          ctx.closePath();
          ctx.fill();
          ctx.stroke();
        });
      });

      // 3. Province Dashed Boundaries from Map_KML.kml
      ctx.strokeStyle = "#94a3b8";
      ctx.lineWidth = 2.4 * scale * Math.sqrt(z);
      ctx.setLineDash([12 * scale, 8 * scale]);
      KML_TERRITORIES.provinces.forEach(([pName, rings]) => {
        const selP = dashState.province !== "ALL" && dashState.province === pName;
        if (selP) {
          ctx.save();
          ctx.setLineDash([]);
          ctx.strokeStyle = "#0d6832";
          ctx.lineWidth = 4 * scale * Math.sqrt(z);
        }
        rings.forEach(flat => {
          ctx.beginPath();
          for (let i = 0; i < flat.length; i += 2) {
            const [x, y] = toPx(flat[i] / sc, flat[i + 1] / sc);
            if (i === 0) ctx.moveTo(x, y); else ctx.lineTo(x, y);
          }
          ctx.closePath();
          ctx.stroke();
        });
        if (selP) ctx.restore();
      });
      ctx.setLineDash([]);
      ctx.restore();

      // 4. Neighbor Country Labels & Province / Dealer Territory Labels
      ctx.save();
      ctx.fillStyle = "#94a3b8";
      ctx.font = `600 ${Math.round(32 * scale)}px Arial, sans-serif`;
      ctx.textAlign = "center";
      ctx.textBaseline = "middle";
      [
        ["T H A I L A N D", 102.68, 14.32],
        ["L A O S", 105.0, 14.86],
        ["V I E T N A M", 107.42, 12.1],
        ["G U L F   O F   T H A I L A N D", 103.05, 10.25]
      ].forEach(([txt, lon, lat]) => {
        const [x, y] = toPx(lon, lat);
        ctx.fillText(txt, x, y);
      });

      const skipProv = new Set(["Phnom Penh", "Kep", "Pailin"]);
      KML_TERRITORIES.provinces.forEach(([name, rings]) => {
        if (skipProv.has(name)) return;
        let bestRing = rings[0], bestA = 0;
        rings.forEach(r => {
          const a = kmlRingCentroid(r, sc)[2];
          if (a > bestA) { bestA = a; bestRing = r; }
        });
        const [cx, cy, area] = kmlRingCentroid(bestRing, sc);
        const [x, y] = toPx(cx, cy);
        const small = area < 0.12;
        ctx.fillStyle = dashState.province === name ? "#0d6832" : "#7e8894";
        ctx.font = `600 ${Math.round((small ? 17 : 22) * scale * Math.min(1.3, Math.sqrt(z)))}px Arial, sans-serif`;
        ctx.fillText(name.toUpperCase(), x, y);
      });

      // KML Dealer Territory Labels
      if (dashState.showDealerLabels) {
        KML_TERRITORIES.dealers.forEach(([dlr, reg, provs, rings]) => {
          let bestRing = rings[0], bestA = 0;
          rings.forEach(r => {
            const a = kmlRingCentroid(r, sc)[2];
            if (a > bestA) { bestA = a; bestRing = r; }
          });
          const [cx, cy, area] = kmlRingCentroid(bestRing, sc);
          if (area < 0.035 && z < 1.8 && dashState.dealer !== dlr) return;
          const [x, y] = toPx(cx, cy);
          const active = dashState.dealer === dlr || (dashState.region === reg && dashState.region !== "ALL");
          ctx.fillStyle = active ? "#065f46" : "rgba(71, 85, 105, 0.72)";
          ctx.font = `bold ${Math.round((active ? 19 : 15) * scale * Math.min(1.25, Math.sqrt(z)))}px Arial, sans-serif`;
          ctx.fillText(dlr, x, y + 18 * scale);
        });
      }
      ctx.restore();

      // 5. Concentric Win / Lose / Tie Outlet Bubbles
      const pal = {
        Win:  { fill: "rgba(46, 160, 67, 0.56)",  core: "rgba(46, 160, 67, 0.84)",  halo: "rgba(46, 160, 67, 0.22)",  edge: "#14692f" },
        Lose: { fill: "rgba(192, 57, 43, 0.58)",  core: "rgba(192, 57, 43, 0.84)",  halo: "rgba(192, 57, 43, 0.22)",  edge: "#7a1818" },
        Tie:  { fill: "rgba(245, 180, 0, 0.60)",  core: "rgba(245, 180, 0, 0.86)",  halo: "rgba(245, 180, 0, 0.24)",  edge: "#a06e00" }
      };

      if (dashState.showHalos && data.isTemplate && !hasGeoFilter) {
        const pf = dashState.productFilter;
        const hubRings = [
          [104.928, 11.556, 56, (pf === 0 || pf === 1) ? "Lose" : "Win"],
          [103.856, 13.363, 46, "Lose"],
          [103.202, 13.096, 44, "Lose"],
          [105.464, 11.993, 44, pf === 1 ? "Lose" : "Win"],
          [103.530, 10.609, 38, "Win"],
          [104.182, 10.610, 38, "Win"]
        ];
        hubRings.forEach(([lon, lat, rad, kind]) => {
          if (dashState.resultFilter !== "ALL" && dashState.resultFilter !== kind) return;
          const [x, y] = toPx(lon, lat);
          const p = pal[kind];
          ctx.beginPath();
          ctx.arc(x, y, rad * scale * Math.sqrt(z), 0, Math.PI * 2);
          ctx.fillStyle = p.halo;
          ctx.fill();
          ctx.lineWidth = 3.2 * scale;
          ctx.strokeStyle = p.edge;
          ctx.stroke();
        });
      }

      const rendered = [];
      filtered.forEach(o => {
        const p = pal[o._res];
        if (!p) return;
        const [x, y] = toPx(o.lon, o.lat);
        const wCnt = o.pairs.filter(v => v === "W").length;
        const lCnt = o.pairs.filter(v => v === "L").length;
        const dom = dashState.productFilter === "all" ? Math.max(wCnt, lCnt) : 2;
        const rad = (22 + dom * 4) * scale * Math.sqrt(z);

        ctx.beginPath();
        ctx.arc(x, y, rad, 0, Math.PI * 2);
        ctx.fillStyle = p.fill;
        ctx.fill();
        ctx.lineWidth = 3.5 * scale;
        ctx.strokeStyle = p.edge;
        ctx.stroke();

        if (dom >= 3 || dashState.productFilter !== "all") {
          ctx.beginPath();
          ctx.arc(x, y, Math.max(6 * scale, rad - 8 * scale), 0, Math.PI * 2);
          ctx.fillStyle = p.core;
          ctx.fill();
          ctx.lineWidth = 2.4 * scale;
          ctx.strokeStyle = p.edge;
          ctx.stroke();
        }

        if (o._idx === dashState.selectedOutletIdx || o._idx === dashState.hoveredOutletIdx) {
          ctx.beginPath();
          ctx.arc(x, y, rad + 7 * scale, 0, Math.PI * 2);
          ctx.lineWidth = 4 * scale;
          ctx.strokeStyle = "#0f172a";
          ctx.stroke();
        }

        rendered.push({ x, y, r: rad, outlet: o });
      });
      dashState.renderedBubbles = rendered;

      // 6. City labels on top of bubbles (clean, unobstructed map — zero floating overlay boxes)
      ctx.save();
      ctx.textAlign = "left";
      ctx.textBaseline = "middle";
      KH_CITIES.forEach(([name, lat, lon, major]) => {
        const [x, y] = toPx(lon, lat);
        ctx.beginPath();
        ctx.arc(x, y, 5 * scale, 0, Math.PI * 2);
        ctx.fillStyle = "#1c222a";
        ctx.fill();
        ctx.font = `${major ? "bold " : ""}${Math.round((major ? 38 : 29) * scale)}px Georgia, 'Times New Roman', serif`;
        ctx.lineWidth = 5 * scale;
        ctx.strokeStyle = "rgba(255,255,255,0.95)";
        ctx.strokeText(name, x + 12 * scale, y - 4 * scale);
        ctx.fillStyle = "#181e26";
        ctx.fillText(name, x + 12 * scale, y - 4 * scale);
      });
      ctx.restore();
    }

    function bindDashMapCanvasEvents() {
      const canvas = document.getElementById("dash-map-canvas");
      const tip = document.getElementById("dash-map-tooltip");
      if (!canvas || canvas.__bound) return;
      canvas.__bound = true;

      let dragging = false, startX = 0, startY = 0, moved = false;

      const hitTest = (clientX, clientY) => {
        const rect = canvas.getBoundingClientRect();
        const cx = ((clientX - rect.left) / rect.width) * canvas.width;
        const cy = ((clientY - rect.top) / rect.height) * canvas.height;
        const list = dashState.renderedBubbles || [];
        for (let i = list.length - 1; i >= 0; i--) {
          const b = list[i];
          const dx = cx - b.x, dy = cy - b.y;
          if (dx * dx + dy * dy <= (b.r + 6) * (b.r + 6)) return { b, rect };
        }
        return null;
      };

      canvas.addEventListener("mousedown", e => {
        dragging = true;
        moved = false;
        startX = e.clientX;
        startY = e.clientY;
      });

      window.addEventListener("mouseup", () => { dragging = false; });

      canvas.addEventListener("mousemove", e => {
        if (dragging) {
          const dx = e.clientX - startX;
          const dy = e.clientY - startY;
          if (Math.abs(dx) > 3 || Math.abs(dy) > 3) moved = true;
          const rect = canvas.getBoundingClientRect();
          dashState.panX += ((dx / rect.width) * canvas.width) / dashState.zoom;
          dashState.panY += ((dy / rect.height) * canvas.height) / dashState.zoom;
          startX = e.clientX;
          startY = e.clientY;
          drawInteractiveDashboardMap();
          return;
        }
        const hit = hitTest(e.clientX, e.clientY);
        if (hit) {
          const o = hit.b.outlet;
          canvas.style.cursor = "pointer";
          if (dashState.hoveredOutletIdx !== o._idx) {
            dashState.hoveredOutletIdx = o._idx;
            drawInteractiveDashboardMap();
          }
          if (tip) {
            tip.classList.remove("hidden");
            const lx = Math.min(hit.rect.width - 245, Math.max(8, e.clientX - hit.rect.left + 14));
            const ly = Math.min(hit.rect.height - 95, Math.max(8, e.clientY - hit.rect.top - 18));
            tip.style.left = `${lx}px`;
            tip.style.top = `${ly}px`;
            tip.innerHTML = `
              <div class="font-extrabold text-emerald-300">${escapeAttr(o.name)}</div>
              <div class="text-[10px] text-slate-300">${escapeAttr(o.region)}-${escapeAttr(o.dealer)} • ${escapeAttr(o.province)} (${o.lat.toFixed(4)}, ${o.lon.toFixed(4)})</div>
              <div class="text-[10px] font-bold mt-1">
                CB LITE: ${o.pairs[0]} | WATER: ${o.pairs[1]} | EXPREZ: ${o.pairs[2]} | WURKZ: ${o.pairs[3]}
                <span class="ml-1 px-1.5 py-0.5 rounded bg-white/15 text-white">${o._res.toUpperCase()}</span>
              </div>
            `;
          }
        } else {
          canvas.style.cursor = "grab";
          if (dashState.hoveredOutletIdx !== -1) {
            dashState.hoveredOutletIdx = -1;
            drawInteractiveDashboardMap();
          }
          if (tip) tip.classList.add("hidden");
        }
      });

      canvas.addEventListener("mouseleave", () => {
        if (tip) tip.classList.add("hidden");
        if (dashState.hoveredOutletIdx !== -1) {
          dashState.hoveredOutletIdx = -1;
          drawInteractiveDashboardMap();
        }
      });

      canvas.addEventListener("click", e => {
        if (moved) return;
        const hit = hitTest(e.clientX, e.clientY);
        if (hit) selectDashOutlet(hit.b.outlet._idx, false);
      });

      canvas.addEventListener("wheel", e => {
        e.preventDefault();
        zoomDashMap(e.deltaY < 0 ? 1.15 : 0.87);
      }, { passive: false });
    }

    function downloadDashboardMapPNG() {
      const c = document.getElementById("dash-map-canvas");
      if (!c) return;
      const data = getDashReportData();
      c.toBlob(blob => {
        if (!blob) { showToast("PNG export failed"); return; }
        const fname = `CMFB_KML_Win_Lose_Map_${data.regionDealer}_${data.reportDate}.png`;
        if (typeof triggerBlobDownload === "function") {
          triggerBlobDownload(blob, fname);
        } else {
          const url = URL.createObjectURL(blob);
          const a = document.createElement("a");
          a.href = url; a.download = fname;
          document.body.appendChild(a); a.click(); a.remove();
          setTimeout(() => URL.revokeObjectURL(url), 4000);
        }
        showToast("🖼️ Downloaded " + fname);
      }, "image/png");
    }"""


def replace_block(text: str, start_marker: str, end_marker: str, replacement: str, include_end: bool = True) -> str:
    s = text.index(start_marker)
    e = text.index(end_marker, s) + (len(end_marker) if include_end else 0)
    return text[:s] + replacement + text[e:]


def patch_file(path: Path, kml_str: str, is_standalone_dashboard: bool = False) -> None:
    html = path.read_text(encoding="utf-8")

    # 1. Inject or update KML_TERRITORIES constant right after KH_CITIES
    kml_const_line = f"    const KML_TERRITORIES = {kml_str};"
    if "const KML_TERRITORIES = " in html:
        s = html.index("    const KML_TERRITORIES = ")
        e = html.index("\n", s)
        html = html[:s] + kml_const_line + html[e:]
    else:
        kh_cities_idx = html.index("    const KH_CITIES = ")
        kh_cities_end = html.index("\n", kh_cities_idx)
        html = html[:kh_cities_end] + "\n" + kml_const_line + html[kh_cities_end:]

    # 2. Replace VIEW 4 HTML section
    view_html = NEW_VIEW_MAP_HTML
    if is_standalone_dashboard:
        view_html = view_html.replace(
            '<section id="view-map" class="hidden space-y-5 spring-in">',
            '<section id="dashboard-winlose-map" class="space-y-5 animate-spring stagger-4">'
        ).replace(
            'onclick="downloadReportExcel()"',
            'onclick="window.location.href=\'/survey\'"'
        ).replace(
            '<span>Download 2-Sheet Excel (.xlsx)</span>',
            '<span>Open Full Survey &amp; Excel Generator</span>'
        )
        html = replace_block(
            html,
            "    <!-- ==================== VIEW 4: INTERACTIVE WIN / LOSE MAP DASHBOARD ==================== -->",
            "    </section>",
            view_html,
            include_end=True,
        )
    else:
        html = replace_block(
            html,
            "    <!-- ==================== VIEW 4: INTERACTIVE WIN / LOSE MAP DASHBOARD ==================== -->",
            "    </section>",
            view_html,
            include_end=True,
        )

    # 3. Replace VIEW 4 JS controller
    js_start = "    // ==================== VIEW 4: INTERACTIVE"
    js_end = '    window.addEventListener("DOMContentLoaded", () => {'
    html = replace_block(html, js_start, js_end, NEW_MAP_DASHBOARD_JS + "\n\n", include_end=False)

    path.write_text(html, encoding="utf-8")
    print("Updated", path, path.stat().st_size, "bytes")


def main() -> None:
    kml_str = KML_JSON.read_text(encoding="utf-8").strip()
    for p in (SURVEY_ARTIFACT, WEB_SURVEY, WEB_TMA):
        patch_file(p, kml_str, is_standalone_dashboard=False)
    for p in (WEB_DASHBOARD, DASHBOARD_ARTIFACT):
        patch_file(p, kml_str, is_standalone_dashboard=True)


if __name__ == "__main__":
    main()
