"""Add the interactive 'Own Product Win / Lose Map Dashboard' to survey_preview.html,
tma_preview.html, and modern_dashboard.html."""
from __future__ import annotations

import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
import winlose_geo as g  # noqa: E402

ARTIFACT_DIR = Path(r"C:\Users\User\.gemini\antigravity\brain\2f593a6e-5e22-4c0d-b703-cb2887e564ca")
SURVEY_ARTIFACT = ARTIFACT_DIR / "survey_preview.html"
DASHBOARD_ARTIFACT = ARTIFACT_DIR / "cmfb_white_dashboard.html"
WEB_SURVEY = ROOT / "app" / "web" / "survey_preview.html"
WEB_TMA = ROOT / "app" / "web" / "tma_preview.html"
WEB_DASHBOARD = ROOT / "app" / "web" / "modern_dashboard.html"


MAP_TAB_BUTTON = """        <button type="button" id="tab-report" onclick="switchTab('report')"
          class="tap-spring py-2.5 font-medium flex items-center gap-1.5 border-b-2 border-transparent transition-colors cursor-pointer whitespace-nowrap"
          style="color: var(--tma-muted);">
          <span>📊</span>
          <span>Generate Report</span>
        </button>
        <button type="button" id="tab-map" onclick="switchTab('map')"
          class="tap-spring py-2.5 font-medium flex items-center gap-1.5 border-b-2 border-transparent transition-colors cursor-pointer whitespace-nowrap"
          style="color: var(--tma-muted);">
          <span>🗺️</span>
          <span>Map Dashboard</span>
          <span class="px-1.5 py-0.5 rounded-full text-[9px] font-extrabold text-white" style="background-color: #0d6832;">LIVE</span>
        </button>"""

MAP_VIEW_HTML = """
    <!-- ==================== VIEW 4: INTERACTIVE WIN / LOSE MAP DASHBOARD ==================== -->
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
                  R1-PTM6 • 34 Outlets
                </span>
              </div>
              <p class="text-xs text-slate-500 mt-0.5">
                Interactive Cambodia province bubble map comparing <strong>CB LITE</strong>, <strong>CAMBODIA WATER 500ml</strong>, <strong>EXPREZ Can</strong> &amp; <strong>WURKZ</strong> vs. top competitors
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

        <!-- 2. Multi-Filter Control Strip -->
        <div class="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-5 gap-3 bg-slate-50/90 p-3.5 rounded-2xl border border-slate-200/80 text-xs">
          <div>
            <label for="dash-source-sel" class="block text-[11px] font-bold text-slate-500 mb-1">Dataset Source</label>
            <select id="dash-source-sel" onchange="onDashSourceChange(this.value)"
              class="w-full rounded-xl bg-white border border-slate-200 px-3 py-2 text-xs font-semibold text-slate-800 focus:outline-none focus:border-emerald-600">
              <option value="template">R1-PTM6 Benchmark (34 Outlets)</option>
              <option value="live">Live Current-Week Submissions</option>
            </select>
          </div>

          <div>
            <label for="dash-province-sel" class="block text-[11px] font-bold text-slate-500 mb-1">Cambodia Province</label>
            <select id="dash-province-sel" onchange="onDashProvinceChange(this.value)"
              class="w-full rounded-xl bg-white border border-slate-200 px-3 py-2 text-xs font-semibold text-slate-800 focus:outline-none focus:border-emerald-600">
              <option value="ALL">All 25 Provinces</option>
            </select>
          </div>

          <div>
            <label for="dash-type-sel" class="block text-[11px] font-bold text-slate-500 mb-1">Outlet Channel Type</label>
            <select id="dash-type-sel" onchange="onDashTypeChange(this.value)"
              class="w-full rounded-xl bg-white border border-slate-200 px-3 py-2 text-xs font-semibold text-slate-800 focus:outline-none focus:border-emerald-600">
              <option value="ALL">All Outlet Channels</option>
              <option value="Drink Shop">Drink Shop</option>
              <option value="Wholesale">Wholesale</option>
              <option value="Wet Market">Wet Market</option>
              <option value="Trolley">Trolley</option>
            </select>
          </div>

          <div>
            <label for="dash-result-sel" class="block text-[11px] font-bold text-slate-500 mb-1">Win / Lose Outcome</label>
            <select id="dash-result-sel" onchange="onDashResultChange(this.value)"
              class="w-full rounded-xl bg-white border border-slate-200 px-3 py-2 text-xs font-semibold text-slate-800 focus:outline-none focus:border-emerald-600">
              <option value="ALL">All Outcomes (Win / Lose / Tie)</option>
              <option value="Win">● Win Outlets Only (CMFB Leads)</option>
              <option value="Lose">● Lose Outlets Only (Competitor Leads)</option>
              <option value="Tie">● Tie Outlets Only (Equal Score)</option>
            </select>
          </div>

          <div>
            <label for="dash-search-inp" class="block text-[11px] font-bold text-slate-500 mb-1">Search Outlet / Location</label>
            <div class="flex items-center gap-1.5">
              <input type="text" id="dash-search-inp" oninput="onDashSearchInput(this.value)"
                placeholder="🔍 Outlet, town, province..."
                class="w-full rounded-xl bg-white border border-slate-200 px-3 py-2 text-xs font-medium text-slate-800 focus:outline-none focus:border-emerald-600" />
              <button type="button" onclick="resetDashboardMapFilters()" title="Reset all filters"
                class="tap-spring px-2.5 py-2 rounded-xl bg-white border border-slate-200 text-slate-600 hover:bg-slate-100 text-xs font-bold cursor-pointer shrink-0">
                ↺
              </button>
            </div>
          </div>
        </div>

        <!-- 3. Head-to-Head Product Matchup Selector Cards (Click any card to filter map) -->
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

        <!-- 4. Executive 5 KPI Summary Cards -->
        <div id="dash-kpi-cards" class="grid grid-cols-2 sm:grid-cols-3 lg:grid-cols-5 gap-3"></div>

        <!-- 5. Main Interactive Map Stage (8 Cols) + Live Outlet Inspector & Product Chart (4 Cols) -->
        <div class="grid grid-cols-1 lg:grid-cols-12 gap-4 items-start">

          <!-- Left 8 Cols: Interactive Cambodia Bubble Map Stage -->
          <div class="lg:col-span-8 rounded-2xl border border-slate-200 bg-slate-100/70 overflow-hidden shadow-sm flex flex-col">
            <!-- Map Top Toolbar: Regional Focus Presets + Zoom + Layer Toggles -->
            <div class="bg-white px-3.5 py-2.5 border-b border-slate-200 flex flex-wrap items-center justify-between gap-2 text-xs">
              <div class="flex flex-wrap items-center gap-1.5">
                <span class="text-[11px] font-bold text-slate-500 mr-1">Region View:</span>
                <button type="button" id="dash-reg-all" onclick="setDashMapViewport('all')"
                  class="tap-spring px-2.5 py-1 rounded-lg text-[11px] font-bold border cursor-pointer bg-emerald-700 text-white border-emerald-700">
                  🇰🇭 All Cambodia
                </button>
                <button type="button" id="dash-reg-pp" onclick="setDashMapViewport('pp')"
                  class="tap-spring px-2.5 py-1 rounded-lg text-[11px] font-semibold border cursor-pointer bg-slate-50 text-slate-700 border-slate-200 hover:bg-slate-100">
                  🏙️ Phnom Penh &amp; Kandal
                </button>
                <button type="button" id="dash-reg-nw" onclick="setDashMapViewport('nw')"
                  class="tap-spring px-2.5 py-1 rounded-lg text-[11px] font-semibold border cursor-pointer bg-slate-50 text-slate-700 border-slate-200 hover:bg-slate-100">
                  🧭 North-West (SR / BTB)
                </button>
                <button type="button" id="dash-reg-south" onclick="setDashMapViewport('south')"
                  class="tap-spring px-2.5 py-1 rounded-lg text-[11px] font-semibold border cursor-pointer bg-slate-50 text-slate-700 border-slate-200 hover:bg-slate-100">
                  🌊 South Coast (KPT / SHV)
                </button>
                <button type="button" id="dash-reg-east" onclick="setDashMapViewport('east')"
                  class="tap-spring px-2.5 py-1 rounded-lg text-[11px] font-semibold border cursor-pointer bg-slate-50 text-slate-700 border-slate-200 hover:bg-slate-100">
                  🌾 East &amp; Mekong
                </button>
              </div>

              <div class="flex items-center gap-1.5">
                <button type="button" onclick="zoomDashMap(1.25)" title="Zoom In"
                  class="tap-spring w-7 h-7 rounded-lg bg-slate-100 hover:bg-slate-200 border border-slate-200 text-slate-800 font-bold flex items-center justify-center cursor-pointer">
                  ＋
                </button>
                <button type="button" onclick="zoomDashMap(0.8)" title="Zoom Out"
                  class="tap-spring w-7 h-7 rounded-lg bg-slate-100 hover:bg-slate-200 border border-slate-200 text-slate-800 font-bold flex items-center justify-center cursor-pointer">
                  －
                </button>
                <button type="button" onclick="setDashMapViewport('all')" title="Reset Map View"
                  class="tap-spring px-2 py-1 rounded-lg bg-slate-100 hover:bg-slate-200 border border-slate-200 text-slate-700 text-[11px] font-semibold cursor-pointer">
                  Reset
                </button>
              </div>
            </div>

            <!-- Interactive Canvas Container -->
            <div class="relative w-full bg-[#e8ecf0] select-none overflow-hidden" style="aspect-ratio: 2048 / 1760;">
              <canvas id="dash-map-canvas" width="1600" height="1375"
                class="w-full h-full block cursor-grab active:cursor-grabbing"></canvas>

              <!-- Floating Hover Tooltip -->
              <div id="dash-map-tooltip"
                class="hidden pointer-events-none absolute z-20 bg-slate-900/95 text-white rounded-xl px-3 py-2 text-[11px] shadow-xl border border-slate-700 max-w-[260px]">
              </div>
            </div>

            <!-- Map Footer Bar: Layer Toggles & Quick Instructions -->
            <div class="bg-white px-3.5 py-2 border-t border-slate-200 flex flex-wrap items-center justify-between gap-2 text-[11px] text-slate-600">
              <div class="flex flex-wrap items-center gap-3">
                <label class="inline-flex items-center gap-1.5 cursor-pointer font-semibold">
                  <input type="checkbox" id="dash-chk-halos" checked onchange="toggleDashMapLayer('halos', this.checked)" class="rounded text-emerald-600" />
                  <span>Cluster Halo Rings</span>
                </label>
                <label class="inline-flex items-center gap-1.5 cursor-pointer font-semibold">
                  <input type="checkbox" id="dash-chk-callouts" checked onchange="toggleDashMapLayer('callouts', this.checked)" class="rounded text-emerald-600" />
                  <span>Regional Callout Boxes</span>
                </label>
                <label class="inline-flex items-center gap-1.5 cursor-pointer font-semibold">
                  <input type="checkbox" id="dash-chk-table" checked onchange="toggleDashMapLayer('table', this.checked)" class="rounded text-emerald-600" />
                  <span>Movement Summary Overlay</span>
                </label>
              </div>
              <span class="text-slate-400">💡 Tip: Click any bubble to inspect outlet • Scroll or drag to zoom/pan</span>
            </div>
          </div>

          <!-- Right 4 Cols: Selected Outlet Inspector + Stacked Product Win/Lose Distribution -->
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

        <!-- 6. Bottom Interactive Outlet Win / Lose Data Table -->
        <div class="rounded-2xl border border-slate-200 bg-white overflow-hidden shadow-xs">
          <div class="bg-slate-900 text-white px-4 py-3 flex flex-wrap items-center justify-between gap-2">
            <div class="flex items-center gap-2">
              <span class="text-xs sm:text-sm font-bold">Mapped Outlets — Head-to-Head Product Win / Lose Matrix</span>
              <span id="dash-table-count-badge" class="px-2 py-0.5 rounded-full text-[10px] font-bold bg-emerald-500/20 text-emerald-300 border border-emerald-500/30">
                34 Outlets
              </span>
            </div>
            <span class="text-[11px] text-slate-300">Click any outlet row to focus &amp; inspect on the Cambodia map</span>
          </div>

          <div class="max-h-[360px] overflow-y-auto overflow-x-auto">
            <table class="w-full border-collapse text-xs">
              <thead class="sticky top-0 bg-slate-100 text-slate-700 text-[10px] font-bold border-b border-slate-200 z-10">
                <tr>
                  <th class="py-2 px-2 text-center">#</th>
                  <th class="py-2 px-2.5 text-left">Outlet Name</th>
                  <th class="py-2 px-2 text-center">Channel</th>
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
    </section>
"""

MAP_DASHBOARD_JS = """
    // ==================== VIEW 4: INTERACTIVE MAP DASHBOARD CONTROLLER ====================
    let dashState = {
      source: "template",
      province: "ALL",
      outletType: "ALL",
      resultFilter: "ALL",
      productFilter: "all", // 'all' or 0, 1, 2, 3
      search: "",
      selectedOutletIdx: 0,
      hoveredOutletIdx: -1,
      zoom: 1.0,
      panX: 0.0,
      panY: 0.0,
      viewportPreset: "all",
      showHalos: true,
      showCallouts: true,
      showTable: true,
      renderedBubbles: []
    };

    const DASH_VIEWPORTS = {
      all:   { zoom: 1.0,  panX: 0,    panY: 0 },
      pp:    { zoom: 2.35, panX: -120, panY: -250 },
      nw:    { zoom: 2.1,  panX: 330,  panY: 260 },
      south: { zoom: 2.25, panX: 210,  panY: -360 },
      east:  { zoom: 2.0,  panX: -270, panY: -40 }
    };

    function initMapDashboardTab() {
      // Populate 25 provinces dropdown once
      const psel = document.getElementById("dash-province-sel");
      if (psel && psel.options.length <= 1) {
        const pnames = KH_PROVINCES.map(p => p[0]).sort();
        psel.innerHTML = `<option value="ALL">All 25 Provinces</option>` +
          pnames.map(n => `<option value="${escapeAttr(n)}">${escapeAttr(n)}</option>`).join("");
      }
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
      const raw = getActiveMapOutlets(data);
      return raw.map((o, idx) => ({
        ...o,
        _idx: idx,
        _res: computeOutletResult(o.pairs, dashState.productFilter)
      })).filter(o => {
        if (dashState.province !== "ALL" && o.province !== dashState.province) return false;
        if (dashState.outletType !== "ALL" && o.type !== dashState.outletType) return false;
        if (dashState.resultFilter !== "ALL" && o._res !== dashState.resultFilter) return false;
        if (dashState.search) {
          const q = dashState.search.toLowerCase();
          const hay = `${o.name} ${o.province} ${o.type}`.toLowerCase();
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

    function onDashProvinceChange(val) {
      dashState.province = val;
      refreshMapDashboard();
      haptic("light");
    }

    function onDashTypeChange(val) {
      dashState.outletType = val;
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
      refreshMapDashboard();
      haptic("light");
    }

    function resetDashboardMapFilters() {
      dashState.province = "ALL";
      dashState.outletType = "ALL";
      dashState.resultFilter = "ALL";
      dashState.productFilter = "all";
      dashState.search = "";
      document.getElementById("dash-province-sel").value = "ALL";
      document.getElementById("dash-type-sel").value = "ALL";
      document.getElementById("dash-result-sel").value = "ALL";
      document.getElementById("dash-search-inp").value = "";
      setDashMapViewport("all");
      refreshMapDashboard();
      showToast("↺ Map Dashboard filters reset");
    }

    function setDashMapViewport(preset) {
      const vp = DASH_VIEWPORTS[preset] || DASH_VIEWPORTS.all;
      dashState.viewportPreset = preset;
      dashState.zoom = vp.zoom;
      dashState.panX = vp.panX;
      dashState.panY = vp.panY;
      ["all", "pp", "nw", "south", "east"].forEach(k => {
        const b = document.getElementById(`dash-reg-${k}`);
        if (!b) return;
        if (k === preset) {
          b.className = "tap-spring px-2.5 py-1 rounded-lg text-[11px] font-bold border cursor-pointer bg-emerald-700 text-white border-emerald-700";
        } else {
          b.className = "tap-spring px-2.5 py-1 rounded-lg text-[11px] font-semibold border cursor-pointer bg-slate-50 text-slate-700 border-slate-200 hover:bg-slate-100";
        }
      });
      drawInteractiveDashboardMap();
      haptic("light");
    }

    function zoomDashMap(factor) {
      const next = Math.min(4.0, Math.max(1.0, dashState.zoom * factor));
      dashState.zoom = next;
      if (next === 1.0) { dashState.panX = 0; dashState.panY = 0; }
      drawInteractiveDashboardMap();
    }

    function toggleDashMapLayer(layer, checked) {
      if (layer === "halos") dashState.showHalos = checked;
      if (layer === "callouts") dashState.showCallouts = checked;
      if (layer === "table") dashState.showTable = checked;
      drawInteractiveDashboardMap();
    }

    function selectDashOutlet(idx, focusOnMap = false) {
      dashState.selectedOutletIdx = idx;
      const data = getDashReportData();
      const allOutlets = getActiveMapOutlets(data);
      const target = allOutlets[idx];
      if (target && focusOnMap) {
        const W = 1600, H = 1375;
        const ox = ((target.lon - MAP_LON0) / (MAP_LON1 - MAP_LON0)) * W;
        const oy = ((MAP_LAT1 - target.lat) / (MAP_LAT1 - MAP_LAT0)) * H;
        dashState.zoom = Math.max(dashState.zoom, 2.2);
        dashState.panX = (W / 2 - ox);
        dashState.panY = (H / 2 - oy);
      }
      refreshMapDashboard();
      haptic("light");
    }

    function refreshMapDashboard() {
      const data = getDashReportData();
      const allOutlets = getActiveMapOutlets(data);
      const filtered = getDashFilteredOutlets(data);

      const badge = document.getElementById("dash-map-region-badge");
      if (badge) {
        badge.textContent = `${data.regionDealer} • ${filtered.length} / ${allOutlets.length} Outlets`;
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

      // Card 0: All 4 Key Products Combined
      const allRes = allOutlets.map(o => computeOutletResult(o.pairs, "all"));
      const allW = allRes.filter(r => r === "Win").length;
      const allL = allRes.filter(r => r === "Lose").length;
      const allT = allRes.filter(r => r === "Tie").length;
      const allPct = (allW + allL + allT) > 0 ? Math.round((allW / (allW + allL + allT)) * 100) : 0;
      const isAllActive = dashState.productFilter === "all";

      let html = `
        <div onclick="setDashProductFilter('all')"
          class="tap-spring rounded-2xl p-3.5 border-2 cursor-pointer transition-all ${
            isAllActive
              ? 'border-[#0d6832] bg-emerald-50/70 shadow-md'
              : 'border-slate-200 bg-white hover:border-emerald-300'
          }">
          <div class="flex items-center justify-between gap-1 mb-1.5">
            <span class="text-[10px] font-extrabold uppercase tracking-wider text-emerald-800 bg-emerald-100 px-2 py-0.5 rounded-full">
              All 4 Products
            </span>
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
              active
                ? 'border-[#0d6832] bg-emerald-50/70 shadow-md'
                : 'border-slate-200 bg-white hover:border-emerald-300'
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
          <div class="w-full bg-slate-100 h-1.5 rounded-full overflow-hidden">
            <div class="bg-slate-800 h-1.5 rounded-full" style="width: 100%"></div>
          </div>
          <div class="text-[11px] text-slate-500 mt-1.5 font-medium">GPS + Movement Verified</div>
        </div>

        <div onclick="onDashResultChange(dashState.resultFilter === 'Win' ? 'ALL' : 'Win'); document.getElementById('dash-result-sel').value = dashState.resultFilter;"
          class="tap-spring rounded-2xl p-4 border border-emerald-200 bg-emerald-50/40 shadow-xs cursor-pointer">
          <div class="flex items-center justify-between">
            <span class="text-[11px] font-bold text-emerald-800 uppercase">Win Outlets</span>
            <span class="text-[11px] font-extrabold text-emerald-700 bg-emerald-100 px-2 py-0.5 rounded-full">${winPct}%</span>
          </div>
          <div class="text-2xl sm:text-3xl font-extrabold text-[#0b8043] my-1">${nWin}</div>
          <div class="w-full bg-emerald-100 h-1.5 rounded-full overflow-hidden">
            <div class="bg-[#0b8043] h-1.5 rounded-full" style="width: ${winPct}%"></div>
          </div>
          <div class="text-[11px] text-emerald-800/80 mt-1.5 font-medium">CMFB movement leads</div>
        </div>

        <div onclick="onDashResultChange(dashState.resultFilter === 'Lose' ? 'ALL' : 'Lose'); document.getElementById('dash-result-sel').value = dashState.resultFilter;"
          class="tap-spring rounded-2xl p-4 border border-rose-200 bg-rose-50/40 shadow-xs cursor-pointer">
          <div class="flex items-center justify-between">
            <span class="text-[11px] font-bold text-rose-800 uppercase">Lose Outlets</span>
            <span class="text-[11px] font-extrabold text-rose-700 bg-rose-100 px-2 py-0.5 rounded-full">${losePct}%</span>
          </div>
          <div class="text-2xl sm:text-3xl font-extrabold text-[#c62828] my-1">${nLose}</div>
          <div class="w-full bg-rose-100 h-1.5 rounded-full overflow-hidden">
            <div class="bg-[#c62828] h-1.5 rounded-full" style="width: ${losePct}%"></div>
          </div>
          <div class="text-[11px] text-rose-800/80 mt-1.5 font-medium">Competitor movement leads</div>
        </div>

        <div onclick="onDashResultChange(dashState.resultFilter === 'Tie' ? 'ALL' : 'Tie'); document.getElementById('dash-result-sel').value = dashState.resultFilter;"
          class="tap-spring rounded-2xl p-4 border border-amber-200 bg-amber-50/40 shadow-xs cursor-pointer">
          <div class="flex items-center justify-between">
            <span class="text-[11px] font-bold text-amber-800 uppercase">Tie Outlets</span>
            <span class="text-[11px] font-extrabold text-amber-800 bg-amber-100 px-2 py-0.5 rounded-full">${tiePct}%</span>
          </div>
          <div class="text-2xl sm:text-3xl font-extrabold text-[#b7791f] my-1">${nTie}</div>
          <div class="w-full bg-amber-100 h-1.5 rounded-full overflow-hidden">
            <div class="bg-[#f5b400] h-1.5 rounded-full" style="width: ${tiePct}%"></div>
          </div>
          <div class="text-[11px] text-amber-800/80 mt-1.5 font-medium">Equal movement score</div>
        </div>

        <div class="rounded-2xl p-4 border border-slate-200 bg-gradient-to-br from-emerald-900 to-[#0d6832] text-white shadow-xs col-span-2 sm:col-span-1">
          <div class="text-[11px] font-bold text-emerald-200 uppercase">CMFB Win Rate</div>
          <div class="text-2xl sm:text-3xl font-extrabold text-white my-1">${winPct}%</div>
          <div class="w-full bg-emerald-950/60 h-1.5 rounded-full overflow-hidden">
            <div class="bg-emerald-300 h-1.5 rounded-full" style="width: ${winPct}%"></div>
          </div>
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
              <span class="font-semibold text-slate-700">${escapeAttr(o.type)}</span> •
              <span class="font-semibold text-emerald-700">${escapeAttr(o.province)}</span>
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
      const stats = KH_PROVINCES.map(([pName]) => {
        let w = 0, l = 0, t = 0;
        allOutlets.forEach(o => {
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
          <tr onclick="onDashProvinceChange('${p.name === dashState.province ? 'ALL' : escapeAttr(p.name)}'); document.getElementById('dash-province-sel').value = dashState.province;"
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
            <td class="py-2 px-2 text-center text-slate-700">${escapeAttr(o.type)}</td>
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

      ctx.fillStyle = "#e8ecf0";
      ctx.fillRect(0, 0, W, H);

      // 1. Silhouette halo & province polygons
      ctx.save();
      ctx.lineJoin = "round";
      ctx.strokeStyle = "#68727e";
      ctx.lineWidth = 8 * scale * Math.sqrt(z);
      KH_PROVINCES.forEach(([, rings]) => {
        rings.forEach(flat => {
          ctx.beginPath();
          for (let i = 0; i < flat.length; i += 2) {
            const [x, y] = toPx(flat[i] / 100, flat[i + 1] / 100);
            if (i === 0) ctx.moveTo(x, y); else ctx.lineTo(x, y);
          }
          ctx.closePath();
          ctx.stroke();
        });
      });

      KH_PROVINCES.forEach(([pName, rings]) => {
        const isSelectedProv = dashState.province !== "ALL" && dashState.province === pName;
        ctx.fillStyle = isSelectedProv ? "#ecfdf5" : "#fcfdfe";
        rings.forEach(flat => {
          ctx.beginPath();
          for (let i = 0; i < flat.length; i += 2) {
            const [x, y] = toPx(flat[i] / 100, flat[i + 1] / 100);
            if (i === 0) ctx.moveTo(x, y); else ctx.lineTo(x, y);
          }
          ctx.closePath();
          ctx.fill();
        });
      });

      ctx.strokeStyle = "#949eaa";
      ctx.lineWidth = 2.6 * scale * Math.sqrt(z);
      ctx.setLineDash([12 * scale, 8 * scale]);
      KH_PROVINCES.forEach(([, rings]) => {
        rings.forEach(flat => {
          ctx.beginPath();
          for (let i = 0; i < flat.length; i += 2) {
            const [x, y] = toPx(flat[i] / 100, flat[i + 1] / 100);
            if (i === 0) ctx.moveTo(x, y); else ctx.lineTo(x, y);
          }
          ctx.closePath();
          ctx.stroke();
        });
      });
      ctx.setLineDash([]);
      ctx.restore();

      // 2. Neighbor & Province Labels
      ctx.save();
      ctx.fillStyle = "#949ca6";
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
      KH_PROVINCES.forEach(([name, rings]) => {
        if (skipProv.has(name)) return;
        let bestRing = rings[0], bestA = 0;
        rings.forEach(r => {
          const a = flatRingCentroid(r)[2];
          if (a > bestA) { bestA = a; bestRing = r; }
        });
        const [cx, cy, area] = flatRingCentroid(bestRing);
        const [x, y] = toPx(cx, cy);
        const small = area < 0.12;
        ctx.fillStyle = dashState.province === name ? "#0d6832" : "#7e8894";
        ctx.font = `600 ${Math.round((small ? 18 : 24) * scale * Math.min(1.35, Math.sqrt(z)))}px Arial, sans-serif`;
        ctx.fillText(name.toUpperCase(), x, y);
      });
      ctx.restore();

      // 3. Concentric Bubbles & Hit-Testing Registry
      const pal = {
        Win:  { fill: "rgba(46, 160, 67, 0.54)",  core: "rgba(46, 160, 67, 0.82)",  halo: "rgba(46, 160, 67, 0.22)",  edge: "#14692f" },
        Lose: { fill: "rgba(192, 57, 43, 0.56)",  core: "rgba(192, 57, 43, 0.82)",  halo: "rgba(192, 57, 43, 0.22)",  edge: "#7a1818" },
        Tie:  { fill: "rgba(245, 180, 0, 0.58)",  core: "rgba(245, 180, 0, 0.84)",  halo: "rgba(245, 180, 0, 0.24)",  edge: "#a06e00" }
      };

      if (dashState.showHalos && data.isTemplate && dashState.province === "ALL") {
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

        // Highlight ring for selected or hovered outlet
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

      // 4. City labels on top of bubbles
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

      // 5. Optional Overlays (Movement Table Card, Callouts, Legend)
      if (dashState.showTable && z <= 1.35) {
        ctx.save();
        const cx0 = 1130 * scale, cy0 = 28 * scale, cw = 888 * scale, ch = 308 * scale;
        ctx.fillStyle = "rgba(255,255,255,0.96)";
        ctx.strokeStyle = "#0d6832";
        ctx.lineWidth = 3 * scale;
        roundRectPath(ctx, cx0, cy0, cw, ch, 16 * scale);
        ctx.fill();
        ctx.stroke();

        ctx.fillStyle = "#0d6832";
        roundRectPath(ctx, cx0, cy0, cw, 54 * scale, 16 * scale);
        ctx.fill();
        ctx.fillRect(cx0, cy0 + 36 * scale, cw, 18 * scale);

        ctx.fillStyle = "#ffffff";
        ctx.font = `bold ${Math.round(25 * scale)}px Arial, sans-serif`;
        ctx.textAlign = "center";
        ctx.textBaseline = "middle";
        ctx.fillText("CMFB vs Competitor Product Movement", cx0 + cw / 2, cy0 + 27 * scale);

        const hy = cy0 + 76 * scale;
        ctx.fillStyle = "#475569";
        ctx.font = `bold ${Math.round(19 * scale)}px Arial, sans-serif`;
        ctx.textAlign = "left";
        ctx.fillText("CMFB", cx0 + 22 * scale, hy);
        ctx.textAlign = "center";
        ctx.fillText("Movement", cx0 + 345 * scale, hy);
        ctx.fillText("Competitor", cx0 + 520 * scale, hy);
        ctx.fillText("Comp. Win", cx0 + 690 * scale, hy);
        ctx.fillText("Status", cx0 + 815 * scale, hy);

        data.comparisons.forEach((c, idx) => {
          const ry = hy + (46 + idx * 48) * scale;
          const activeRow = String(dashState.productFilter) === String(idx);
          if (activeRow || idx % 2 === 0) {
            ctx.fillStyle = activeRow ? "#d1fae5" : "#f1f8f4";
            roundRectPath(ctx, cx0 + 12 * scale, ry - 18 * scale, cw - 24 * scale, 38 * scale, 8 * scale);
            ctx.fill();
          }
          ctx.fillStyle = "#0d6832";
          ctx.font = `bold ${Math.round(20 * scale)}px Arial, sans-serif`;
          ctx.textAlign = "left";
          ctx.fillText(c.own, cx0 + 22 * scale, ry);

          const ownWin = (c.ownMove ?? 0) > (c.compMove ?? 0);
          ctx.font = `bold ${Math.round(22 * scale)}px Arial, sans-serif`;
          ctx.textAlign = "right";
          ctx.fillStyle = ownWin ? "#0b8043" : "#e53935";
          ctx.fillText(String(c.ownMove ?? "—"), cx0 + 318 * scale, ry);
          ctx.textAlign = "center";
          ctx.fillStyle = "#64748b";
          ctx.fillText(":", cx0 + 345 * scale, ry);
          ctx.textAlign = "left";
          ctx.fillStyle = ownWin ? "#e53935" : "#0b8043";
          ctx.fillText(String(c.compMove ?? "—"), cx0 + 372 * scale, ry);

          ctx.textAlign = "center";
          ctx.fillStyle = "#1e293b";
          ctx.font = `${Math.round(20 * scale)}px Arial, sans-serif`;
          ctx.fillText(c.comp, cx0 + 520 * scale, ry);
          ctx.font = `bold ${Math.round(21 * scale)}px Arial, sans-serif`;
          ctx.fillText(String(c.win), cx0 + 690 * scale, ry);

          ctx.fillStyle = ownWin ? "#d6f0de" : "#f9d9d9";
          roundRectPath(ctx, cx0 + 768 * scale, ry - 15 * scale, 94 * scale, 31 * scale, 8 * scale);
          ctx.fill();
          ctx.fillStyle = ownWin ? "#0b8043" : "#c62828";
          ctx.font = `bold ${Math.round(18 * scale)}px Arial, sans-serif`;
          ctx.fillText(ownWin ? "WIN" : "LOSE", cx0 + 815 * scale, ry + 1 * scale);
        });
        ctx.restore();
      }

      if (dashState.showCallouts && z <= 1.35) {
        const callouts = [
          [36, 36, 740, 215, 103.52, 13.22,
           "North-West Cluster (Siem Reap & Battambang)",
           "Competitor Win Zone: GB SNOW (10 vs 7 CB LITE) &",
           "Vital 500mL (10 vs 7 CAMBODIA WATER) lead in 6/6 outlets."],
          [36, 1310, 790, 1495, 104.92, 11.55,
           "Phnom Penh & Southern Corridor (18 Outlets)",
           "CMFB Stronghold: EXPREZ Can (10 : 8 vs Idol Can 330ml)",
           "and WURKZ (10 : 9 vs Boostrong) win 78% of outlets."]
        ];
        callouts.forEach(([bx0, by0, bx1, by1, tlon, tlat, h1, h2, h3]) => {
          const [tx, ty] = toPx(tlon, tlat);
          const x0 = bx0 * scale, y0 = by0 * scale, x1 = bx1 * scale, y1 = by1 * scale;
          const ax = tx > x1 ? x1 : (tx < x0 ? x0 : (x0 + x1) / 2);
          const ay = ty > y1 ? y1 : (ty < y0 ? y0 : (y0 + y1) / 2);
          ctx.save();
          ctx.strokeStyle = "#1e293b";
          ctx.lineWidth = 3 * scale;
          ctx.setLineDash([14 * scale, 9 * scale]);
          ctx.beginPath();
          ctx.moveTo(ax, ay);
          ctx.lineTo(tx, ty);
          ctx.stroke();
          ctx.setLineDash([]);
          ctx.fillStyle = "rgba(255,255,255,0.96)";
          ctx.strokeStyle = "#1e293b";
          roundRectPath(ctx, x0, y0, x1 - x0, y1 - y0, 12 * scale);
          ctx.fill();
          ctx.stroke();
          ctx.textAlign = "left";
          ctx.textBaseline = "middle";
          ctx.fillStyle = "#0d6832";
          ctx.font = `bold ${Math.round(23 * scale)}px Arial, sans-serif`;
          ctx.fillText(h1, x0 + 20 * scale, y0 + 36 * scale);
          ctx.fillStyle = "#1e293b";
          ctx.font = `${Math.round(21 * scale)}px Arial, sans-serif`;
          ctx.fillText(h2, x0 + 20 * scale, y0 + 88 * scale);
          ctx.fillText(h3, x0 + 20 * scale, y0 + 134 * scale);
          ctx.restore();
        });
      }

      // Legend Card bottom-right
      ctx.save();
      const lx0 = (2048 - 620) * scale, ly0 = (1760 - 308) * scale, lw = 592 * scale, lh = 280 * scale;
      ctx.fillStyle = "rgba(255,255,255,0.96)";
      ctx.strokeStyle = "#282c34";
      ctx.lineWidth = 3 * scale;
      roundRectPath(ctx, lx0, ly0, lw, lh, 16 * scale);
      ctx.fill();
      ctx.stroke();
      ctx.fillStyle = "#0f172a";
      ctx.font = `bold ${Math.round(23 * scale)}px Arial, sans-serif`;
      ctx.textAlign = "left";
      ctx.textBaseline = "middle";
      ctx.fillText(`Geospatial Bubble Legend (${filtered.length} Outlets)`, lx0 + 24 * scale, ly0 + 36 * scale);
      [
        ["Win  — CMFB leads (EXPREZ Can / WURKZ)", "rgba(46, 160, 67, 0.45)", "#2ea043", "#115e26"],
        ["Lose — Competitor leads (GB SNOW / Vital)", "rgba(192, 57, 43, 0.45)", "#c0392b", "#781616"],
        ["Tie  — Equal product movement score", "rgba(245, 180, 0, 0.45)", "#f5b400", "#a56c00"]
      ].forEach(([lbl, halo, core, edge], i) => {
        const cy = ly0 + (94 + i * 62) * scale;
        const cx = lx0 + 48 * scale;
        ctx.beginPath();
        ctx.arc(cx, cy, 22 * scale, 0, Math.PI * 2);
        ctx.fillStyle = halo; ctx.fill();
        ctx.lineWidth = 3.5 * scale; ctx.strokeStyle = edge; ctx.stroke();
        ctx.beginPath();
        ctx.arc(cx, cy, 12 * scale, 0, Math.PI * 2);
        ctx.fillStyle = core; ctx.fill();
        ctx.lineWidth = 2.5 * scale; ctx.strokeStyle = edge; ctx.stroke();
        ctx.fillStyle = "#1e293b";
        ctx.font = `${Math.round(20 * scale)}px Arial, sans-serif`;
        ctx.fillText(lbl, lx0 + 84 * scale, cy);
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
              <div class="text-[10px] text-slate-300">${escapeAttr(o.type)} • ${escapeAttr(o.province)} (${o.lat.toFixed(4)}, ${o.lon.toFixed(4)})</div>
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
        if (hit) {
          selectDashOutlet(hit.b.outlet._idx, false);
        }
      });

      canvas.addEventListener("wheel", e => {
        e.preventDefault();
        zoomDashMap(e.deltaY < 0 ? 1.15 : 0.87);
      }, { passive: false });
    }

    function downloadDashboardMapPNG() {
      const data = getDashReportData();
      mapProductFilter = dashState.productFilter;
      downloadSheet2MapPNG(data);
    }
"""


def patch_survey_preview() -> None:
    html = SURVEY_ARTIFACT.read_text(encoding="utf-8")

    # 1. Add Map Dashboard Tab Button
    old_tab_btn = """        <button type="button" id="tab-report" onclick="switchTab('report')"
          class="tap-spring py-2.5 font-medium flex items-center gap-1.5 border-b-2 border-transparent transition-colors cursor-pointer whitespace-nowrap"
          style="color: var(--tma-muted);">
          <span>📊</span>
          <span>Generate Report</span>
        </button>"""
    if 'id="tab-map"' not in html:
        assert old_tab_btn in html, "old_tab_btn not found"
        html = html.replace(old_tab_btn, MAP_TAB_BUTTON, 1)

    # 2. Add #view-map section right after #view-report
    target_end_report = """      <!-- Visual Sheet 2 Preview: Own Product Win / Lose Geospatial Map -->
      <div id="report-sheet2-wrap" class="overflow-x-auto rounded-2xl border shadow-lg" style="border-color: var(--tma-border);">
        <div id="report-preview-sheet2" class="min-w-[1040px] bg-white text-slate-900 p-4 space-y-3.5"></div>
      </div>
    </section>"""
    if 'id="view-map"' not in html:
        assert target_end_report in html, "target_end_report not found"
        html = html.replace(target_end_report, target_end_report + "\n" + MAP_VIEW_HTML, 1)

    # 3. Update switchTab() to support 'map'
    old_switch_tab = """    function switchTab(tab) {
      activeTab = tab;
      const tNew = document.getElementById("tab-new");
      const tHist = document.getElementById("tab-history");
      const tRep = document.getElementById("tab-report");
      const vNew = document.getElementById("view-new");
      const vHist = document.getElementById("view-history");
      const vRep = document.getElementById("view-report");
      const footer = document.getElementById("action-footer");
      const util = document.getElementById("utility-actions");
      const editBanner = document.getElementById("edit-mode-banner");

      const hInner = document.getElementById("header-inner");
      const nInner = document.getElementById("nav-inner");
      const mainEl = document.getElementById("main-container");

      [tNew, tHist, tRep].forEach(el => {
        el.style.borderColor = "transparent";
        el.style.color = "var(--tma-muted)";
        el.classList.remove("font-semibold");
        el.classList.add("font-medium");
      });

      const activeBtn = tab === "new" ? tNew : tab === "history" ? tHist : tRep;
      activeBtn.style.borderColor = "var(--tma-accent)";
      activeBtn.style.color = "var(--tma-accent)";
      activeBtn.classList.remove("font-medium");
      activeBtn.classList.add("font-semibold");

      vNew.classList.add("hidden");
      vHist.classList.add("hidden");
      vRep.classList.add("hidden");

      // Expand container width cleanly on Generate Report tab so 2-column report fits nicely on desktop
      const maxWClass = tab === "report" ? "max-w-6xl" : "max-w-3xl";
      const prevClass = tab === "report" ? "max-w-3xl" : "max-w-6xl";
      [hInner, nInner, mainEl].forEach(el => {
        el.classList.remove(prevClass);
        el.classList.add(maxWClass);
      });

      if (tab === "new") {
        vNew.classList.remove("hidden");
        util.classList.remove("hidden");
        if (editingId) editBanner.classList.remove("hidden");
        if (state.final_summary_report_type) footer.classList.remove("hidden");
      } else if (tab === "history") {
        vHist.classList.remove("hidden");
        util.classList.add("hidden");
        editBanner.classList.add("hidden");
        footer.classList.add("hidden");
        renderHistory();
      } else {
        vRep.classList.remove("hidden");
        util.classList.add("hidden");
        editBanner.classList.add("hidden");
        footer.classList.add("hidden");
        initReportTab();
      }
      updateMainButton();
      haptic("light");
    }"""

    new_switch_tab = """    function switchTab(tab) {
      activeTab = tab;
      const tNew = document.getElementById("tab-new");
      const tHist = document.getElementById("tab-history");
      const tRep = document.getElementById("tab-report");
      const tMap = document.getElementById("tab-map");
      const vNew = document.getElementById("view-new");
      const vHist = document.getElementById("view-history");
      const vRep = document.getElementById("view-report");
      const vMap = document.getElementById("view-map");
      const footer = document.getElementById("action-footer");
      const util = document.getElementById("utility-actions");
      const editBanner = document.getElementById("edit-mode-banner");

      const hInner = document.getElementById("header-inner");
      const nInner = document.getElementById("nav-inner");
      const mainEl = document.getElementById("main-container");

      [tNew, tHist, tRep, tMap].filter(Boolean).forEach(el => {
        el.style.borderColor = "transparent";
        el.style.color = "var(--tma-muted)";
        el.classList.remove("font-semibold");
        el.classList.add("font-medium");
      });

      const activeBtn = tab === "new" ? tNew : tab === "history" ? tHist : tab === "report" ? tRep : tMap;
      if (activeBtn) {
        activeBtn.style.borderColor = "var(--tma-accent)";
        activeBtn.style.color = "var(--tma-accent)";
        activeBtn.classList.remove("font-medium");
        activeBtn.classList.add("font-semibold");
      }

      [vNew, vHist, vRep, vMap].filter(Boolean).forEach(v => v.classList.add("hidden"));

      // Expand container width cleanly on Generate Report and Map Dashboard tabs
      const isWide = tab === "report" || tab === "map";
      [hInner, nInner, mainEl].forEach(el => {
        el.classList.remove("max-w-3xl", "max-w-6xl", "max-w-7xl");
        el.classList.add(tab === "map" ? "max-w-7xl" : (isWide ? "max-w-6xl" : "max-w-3xl"));
      });

      if (tab === "new") {
        vNew.classList.remove("hidden");
        util.classList.remove("hidden");
        if (editingId) editBanner.classList.remove("hidden");
        if (state.final_summary_report_type) footer.classList.remove("hidden");
      } else if (tab === "history") {
        vHist.classList.remove("hidden");
        util.classList.add("hidden");
        editBanner.classList.add("hidden");
        footer.classList.add("hidden");
        renderHistory();
      } else if (tab === "report") {
        vRep.classList.remove("hidden");
        util.classList.add("hidden");
        editBanner.classList.add("hidden");
        footer.classList.add("hidden");
        initReportTab();
      } else if (tab === "map") {
        vMap.classList.remove("hidden");
        util.classList.add("hidden");
        editBanner.classList.add("hidden");
        footer.classList.add("hidden");
        initMapDashboardTab();
      }
      updateMainButton();
      haptic("light");
    }"""

    if "const tMap = document.getElementById(\"tab-map\");" not in html:
        assert old_switch_tab in html, "old_switch_tab not found"
        html = html.replace(old_switch_tab, new_switch_tab, 1)

    # 4. Inject MAP_DASHBOARD_JS and open the 'map' tab on boot so user immediately sees the Map Dashboard
    old_boot = """    window.addEventListener("DOMContentLoaded", () => {
      state = createEmptyState();
      document.getElementById("report_date").value = state.report_date;
      loadHistory(); // auto-prune older weeks immediately on boot
      updateHistoryBadge();
      updateCategoryButtons();
      initTelegramWebApp();
    });"""

    new_boot = MAP_DASHBOARD_JS + """
    window.addEventListener("DOMContentLoaded", () => {
      state = createEmptyState();
      document.getElementById("report_date").value = state.report_date;
      loadHistory(); // auto-prune older weeks immediately on boot
      updateHistoryBadge();
      updateCategoryButtons();
      initTelegramWebApp();
      switchTab("map");
    });"""

    if "function initMapDashboardTab()" not in html:
        assert old_boot in html, "old_boot not found"
        html = html.replace(old_boot, new_boot, 1)

    for dst in (SURVEY_ARTIFACT, WEB_SURVEY, WEB_TMA):
        dst.write_text(html, encoding="utf-8")
        print("Updated", dst, dst.stat().st_size, "bytes")


def patch_modern_dashboard() -> None:
    """Embed the interactive Cambodia Own Product Win/Lose Map section into modern_dashboard.html."""
    html = WEB_DASHBOARD.read_text(encoding="utf-8")
    survey_html = SURVEY_ARTIFACT.read_text(encoding="utf-8")

    # Extract KH_PROVINCES, KH_CITIES, SAMPLE_MAP_OUTLETS lines from survey_preview.html
    data_lines = []
    for prefix in ("    const KH_PROVINCES = ", "    const KH_CITIES = ", "    const SAMPLE_MAP_OUTLETS = "):
        s = survey_html.index(prefix)
        e = survey_html.index("\n", s)
        data_lines.append(survey_html[s:e])
    embedded_geo_consts = "\n".join(data_lines)

    # Clean ORD suffixes from modern_dashboard.html display text
    for old_lbl, new_lbl in [
        ("EXPREZ Can ORD / NCP", "EXPREZ Can"),
        ("EXPREZ Can ORD", "EXPREZ Can"),
        ("CB LITE ORD & NCP", "CB LITE"),
        ("CB LITE ORD", "CB LITE"),
        ("GB SNOW ORD", "GB SNOW"),
        ("WURKZ ORD & NCP", "WURKZ"),
        ("WURKZ ORD", "WURKZ"),
        ("Boostrong ORD", "Boostrong"),
        ("DAZZ ORD", "DAZZ"),
    ]:
        html = html.replace(old_lbl, new_lbl)

    # Strip the <section id="view-map"...> outer wrapper to embed directly as a dashboard section
    inner_map_card = MAP_VIEW_HTML.replace(
        '<section id="view-map" class="hidden space-y-5 spring-in">',
        '<section id="dashboard-winlose-map" class="space-y-5 animate-spring stagger-4">'
    ).replace(
        'onclick="downloadReportExcel()"',
        'onclick="window.location.href=\'/survey\'"'
    ).replace(
        '<span>Download 2-Sheet Excel (.xlsx)</span>',
        '<span>Open Full Survey &amp; Excel Generator</span>'
    )

    marker = "    <!-- ==================== 2. ANALYTICS CHARTS SECTION ==================== -->"
    if 'id="dashboard-winlose-map"' not in html and marker in html:
        html = html.replace(marker, inner_map_card + "\n\n" + marker, 1)

    helper_shim = """
    const MAP_LON0 = 102.0, MAP_LON1 = 107.9, MAP_LAT0 = 10.0, MAP_LAT1 = 15.0;
    const MAP_MATCHUPS = [
      { idx: 0, own: "CB LITE", short: "CB LITE", comp: "GB SNOW", tOwnMove: 7, tCompMove: 10, tCompWin: 18 },
      { idx: 1, own: "CAMBODIA WATER 500ml", short: "WATER 500", comp: "Vital 500mL", tOwnMove: 7, tCompMove: 10, tCompWin: 21 },
      { idx: 2, own: "EXPREZ Can", short: "EXPREZ Can", comp: "Idol Can 330ml", tOwnMove: 10, tCompMove: 8, tCompWin: 17 },
      { idx: 3, own: "WURKZ", short: "WURKZ", comp: "Boostrong", tOwnMove: 10, tCompMove: 9, tCompWin: 17 }
    ];
    function escapeAttr(val) {
      return String(val ?? "").replace(/&/g, "&amp;").replace(/"/g, "&quot;").replace(/</g, "&lt;").replace(/>/g, "&gt;");
    }
    function haptic() {}
    function roundRectPath(ctx, x, y, w, h, r) {
      ctx.beginPath();
      ctx.moveTo(x + r, y);
      ctx.lineTo(x + w - r, y);
      ctx.quadraticCurveTo(x + w, y, x + w, y + r);
      ctx.lineTo(x + w, y + h - r);
      ctx.quadraticCurveTo(x + w, y + h, x + w - r, y + h);
      ctx.lineTo(x + r, y + h);
      ctx.quadraticCurveTo(x, y + h, x, y + h - r);
      ctx.lineTo(x, y + r);
      ctx.quadraticCurveTo(x, y, x + r, y);
      ctx.closePath();
    }
    function flatRingCentroid(flat) {
      let a = 0, cx = 0, cy = 0;
      const n = (flat.length >> 1) - 1;
      for (let i = 0; i < n; i++) {
        const x0 = flat[i * 2] / 100, y0 = flat[i * 2 + 1] / 100;
        const x1 = flat[(i + 1) * 2] / 100, y1 = flat[(i + 1) * 2 + 1] / 100;
        const cr = x0 * y1 - x1 * y0;
        a += cr; cx += (x0 + x1) * cr; cy += (y0 + y1) * cr;
      }
      a *= 0.5;
      if (Math.abs(a) < 1e-12) return [flat[0] / 100, flat[1] / 100, 0];
      return [cx / (6 * a), cy / (6 * a), Math.abs(a)];
    }
    function computeOutletResult(pairs, filterKey) {
      if (filterKey !== "all" && filterKey !== undefined && filterKey !== null) {
        const v = pairs[Number(filterKey)];
        return v === "W" ? "Win" : v === "L" ? "Lose" : v === "T" ? "Tie" : "No data";
      }
      let w = 0, l = 0, t = 0;
      pairs.forEach(p => { if (p === "W") w++; else if (p === "L") l++; else if (p === "T") t++; });
      if (w + l + t === 0) return "No data";
      return w > l ? "Win" : (l > w ? "Lose" : "Tie");
    }
    function getTemplateSampleReportData() {
      return {
        isTemplate: true,
        regionDealer: "R1-PTM6",
        reportDate: "2026-11-07",
        comparisons: [
          { own: "CB LITE", ownMove: 7, comp: "GB SNOW", compMove: 10, win: 18 },
          { own: "CAMBODIA WATER 500ml", ownMove: 7, comp: "Vital 500mL", compMove: 10, win: 21 },
          { own: "EXPREZ Can", ownMove: 10, comp: "Idol Can 330ml", compMove: 8, win: 17 },
          { own: "WURKZ", ownMove: 10, comp: "Boostrong", compMove: 9, win: 17 }
        ]
      };
    }
    function computeLiveReportData() { return null; }
    function getActiveMapOutlets() { return SAMPLE_MAP_OUTLETS.map(o => ({ ...o, pairs: [...o.pairs] })); }
    function downloadSheet2MapPNG() {
      const c = document.getElementById("dash-map-canvas");
      if (!c) return;
      c.toBlob(blob => {
        if (!blob) return;
        const url = URL.createObjectURL(blob);
        const a = document.createElement("a");
        a.href = url;
        a.download = "CMFB_Own_Product_Win_Lose_Map_Dashboard.png";
        document.body.appendChild(a);
        a.click();
        a.remove();
        setTimeout(() => URL.revokeObjectURL(url), 4000);
        showToast("🖼️ Downloaded CMFB_Own_Product_Win_Lose_Map_Dashboard.png");
      }, "image/png");
    }
"""

    boot_marker = '    window.addEventListener("DOMContentLoaded", () => {\n      renderTable(SUBMISSIONS);\n    });'
    if "function initMapDashboardTab()" not in html and boot_marker in html:
        html = html.replace(
            boot_marker,
            embedded_geo_consts + "\n" + helper_shim + "\n" + MAP_DASHBOARD_JS +
            '\n    window.addEventListener("DOMContentLoaded", () => {\n      renderTable(SUBMISSIONS);\n      initMapDashboardTab();\n    });',
            1,
        )

    for dst in (WEB_DASHBOARD, DASHBOARD_ARTIFACT):
        dst.write_text(html, encoding="utf-8")
        print("Updated", dst, dst.stat().st_size, "bytes")


if __name__ == "__main__":
    patch_survey_preview()
    patch_modern_dashboard()
