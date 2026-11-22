"""Upgrade Map Dashboard in survey_preview.html & modern_dashboard.html:
1. Embed Map_KML.kml dissolved 65 Dealer Territories & 25 Provinces (exact official R1-R8 mapping).
2. Small, crisp, minimal outlet points (no giant overlapping blobs or hub rings).
3. Short, clean single-row filter bar: Region, Dealer, Province, Category, Product.
4. Premium, minimal white dashboard UI with Framer-Motion-style smooth spring animations.
"""
from __future__ import annotations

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
      <!-- Clean & Premium White Executive Dashboard Container -->
      <div class="bg-gradient-to-b from-white via-white to-slate-50/70 text-slate-900 rounded-3xl p-4 sm:p-6 border border-slate-200/80 shadow-[0_20px_50px_-24px_rgba(15,23,42,0.14)] space-y-5">

        <!-- 1. Minimal Executive Header & Quick Export -->
        <div class="flex flex-wrap items-center justify-between gap-4 pb-4 border-b border-slate-100">
          <div class="flex items-center gap-3.5">
            <div class="w-10 h-10 rounded-2xl bg-gradient-to-br from-emerald-500 to-[#0d6832] text-white flex items-center justify-center shrink-0 shadow-sm">
              <svg class="w-5 h-5" fill="none" stroke="currentColor" stroke-width="2" viewBox="0 0 24 24">
                <path stroke-linecap="round" stroke-linejoin="round" d="M9 20l-5.447-2.724A1 1 0 013 16.382V5.618a1 1 0 011.447-.894L9 7m0 13l6-3m-6 3V7m6 10l4.553 2.276A1 1 0 0021 18.382V7.618a1 1 0 00-.553-.894L15 4m0 13V4m0 0L9 7"/>
              </svg>
            </div>
            <div>
              <div class="flex flex-wrap items-center gap-2">
                <h2 class="text-base sm:text-lg font-extrabold text-slate-900 tracking-tight">Own Product Win / Lose Map Dashboard</h2>
                <span id="dash-map-region-badge" class="px-2.5 py-0.5 rounded-full text-[11px] font-bold bg-emerald-50 text-emerald-700 border border-emerald-200/80">
                  65 Dealers • 34 Outlets
                </span>
              </div>
              <p class="text-xs text-slate-500 mt-0.5">
                Cambodia KML Territory Analytics • <strong>CB LITE</strong>, <strong>CAMBODIA WATER 500ml</strong>, <strong>EXPREZ Can</strong> &amp; <strong>WURKZ</strong>
              </p>
            </div>
          </div>

          <div class="flex flex-wrap items-center gap-2">
            <select id="dash-source-sel" onchange="onDashSourceChange(this.value)"
              class="rounded-xl bg-slate-50 hover:bg-slate-100 border border-slate-200/90 px-3 py-2 text-xs font-semibold text-slate-700 focus:outline-none focus:border-emerald-600 transition-colors cursor-pointer">
              <option value="template">Sample (34 Outlets)</option>
              <option value="live">Live Week Data</option>
            </select>
            <button type="button" onclick="downloadDashboardMapPNG()"
              class="tap-spring px-3.5 py-2 rounded-xl text-xs font-semibold bg-white text-slate-700 border border-slate-200 hover:border-emerald-300 hover:text-emerald-700 shadow-xs cursor-pointer flex items-center gap-1.5">
              <span>🖼️</span>
              <span>PNG</span>
            </button>
            <button type="button" onclick="downloadReportExcel()"
              class="tap-spring px-3.5 py-2 rounded-xl text-xs font-bold text-white shadow-sm hover:opacity-95 cursor-pointer flex items-center gap-1.5"
              style="background-color: #0d6832;">
              <span>📥</span>
              <span>Excel (.xlsx)</span>
            </button>
          </div>
        </div>

        <!-- 2. Short & Clean 5-Filter Bar (Region · Dealer · Province · Category · Product) -->
        <div class="bg-slate-50/80 backdrop-blur-xs p-3 rounded-2xl border border-slate-200/70 flex flex-wrap items-end gap-2.5">
          <div class="flex-1 min-w-[96px]">
            <label for="dash-region-sel" class="block text-[10px] font-bold uppercase tracking-wider text-slate-400 mb-1">Region</label>
            <select id="dash-region-sel" onchange="onDashRegionChange(this.value)"
              class="w-full rounded-xl bg-white border border-slate-200/90 px-2.5 py-2 text-xs font-semibold text-slate-800 shadow-2xs focus:outline-none focus:border-emerald-600 transition-all cursor-pointer">
              <option value="ALL">All</option>
              <option value="R1">R1</option>
              <option value="R2">R2</option>
              <option value="R3">R3</option>
              <option value="R4">R4</option>
              <option value="R5">R5</option>
              <option value="R6">R6</option>
              <option value="R7">R7</option>
              <option value="R8">R8</option>
            </select>
          </div>

          <div class="flex-1 min-w-[104px]">
            <label for="dash-dealer-sel" class="block text-[10px] font-bold uppercase tracking-wider text-slate-400 mb-1">Dealer</label>
            <select id="dash-dealer-sel" onchange="onDashDealerChange(this.value)"
              class="w-full rounded-xl bg-white border border-slate-200/90 px-2.5 py-2 text-xs font-semibold text-slate-800 shadow-2xs focus:outline-none focus:border-emerald-600 transition-all cursor-pointer">
              <option value="ALL">All</option>
            </select>
          </div>

          <div class="flex-1 min-w-[130px]">
            <label for="dash-province-sel" class="block text-[10px] font-bold uppercase tracking-wider text-slate-400 mb-1">Province</label>
            <select id="dash-province-sel" onchange="onDashProvinceChange(this.value)"
              class="w-full rounded-xl bg-white border border-slate-200/90 px-2.5 py-2 text-xs font-semibold text-slate-800 shadow-2xs focus:outline-none focus:border-emerald-600 transition-all cursor-pointer">
              <option value="ALL">All</option>
            </select>
          </div>

          <div class="flex-1 min-w-[116px]">
            <label for="dash-cat-sel" class="block text-[10px] font-bold uppercase tracking-wider text-slate-400 mb-1">Category</label>
            <select id="dash-cat-sel" onchange="onDashCategoryChange(this.value)"
              class="w-full rounded-xl bg-white border border-slate-200/90 px-2.5 py-2 text-xs font-semibold text-slate-800 shadow-2xs focus:outline-none focus:border-emerald-600 transition-all cursor-pointer">
              <option value="ALL">All</option>
              <option value="BEER">BEER</option>
              <option value="BEVERAGE">BEVERAGE</option>
              <option value="WATER">WATER</option>
            </select>
          </div>

          <div class="flex-1 min-w-[140px]">
            <label for="dash-prod-sel" class="block text-[10px] font-bold uppercase tracking-wider text-slate-400 mb-1">Product</label>
            <select id="dash-prod-sel" onchange="onDashProductDropdownChange(this.value)"
              class="w-full rounded-xl bg-white border border-slate-200/90 px-2.5 py-2 text-xs font-semibold text-slate-800 shadow-2xs focus:outline-none focus:border-emerald-600 transition-all cursor-pointer">
              <option value="all">All</option>
              <option value="0">CB LITE</option>
              <option value="1">CAMBODIA WATER 500ml</option>
              <option value="2">EXPREZ Can</option>
              <option value="3">WURKZ</option>
            </select>
          </div>

          <button type="button" onclick="resetDashboardMapFilters()" title="Reset Filters"
            class="tap-spring px-3 py-2 rounded-xl bg-white hover:bg-slate-100 border border-slate-200 text-slate-600 text-xs font-bold shadow-2xs cursor-pointer shrink-0">
            ↺ Reset
          </button>
        </div>

        <!-- 3. Elegant 5 KPI Analytics Cards (Framer-Motion-style Staggered Spring) -->
        <div id="dash-kpi-cards" class="grid grid-cols-2 sm:grid-cols-3 lg:grid-cols-5 gap-3"></div>

        <!-- 4. Head-to-Head Product Matchup Cards -->
        <div id="dash-matchup-cards" class="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-5 gap-3"></div>

        <!-- 5. Main Interactive KML Map (8 Cols) + Clean Analytics Sidebar (4 Cols) -->
        <div class="grid grid-cols-1 lg:grid-cols-12 gap-4 items-start">

          <!-- Left 8 Cols: Ultra-Clean Cambodia KML Territory Map -->
          <div class="lg:col-span-8 rounded-2xl border border-slate-200/80 bg-white overflow-hidden shadow-[0_8px_30px_-14px_rgba(15,23,42,0.10)] flex flex-col">
            <!-- Map Canvas with Floating Minimal Zoom Controls -->
            <div class="relative w-full bg-[#eef2f6] select-none overflow-hidden" style="aspect-ratio: 2048 / 1760;">
              <canvas id="dash-map-canvas" width="1600" height="1375"
                class="w-full h-full block cursor-grab active:cursor-grabbing"></canvas>

              <!-- Minimal Floating Glass Zoom Pill (Top-Right) -->
              <div class="absolute top-3 right-3 z-10 flex flex-col gap-1 bg-white/90 backdrop-blur-md p-1 rounded-xl border border-slate-200/80 shadow-md">
                <button type="button" onclick="zoomDashMap(1.25)" title="Zoom In"
                  class="tap-spring w-7 h-7 rounded-lg hover:bg-slate-100 text-slate-700 font-bold text-sm flex items-center justify-center cursor-pointer">＋</button>
                <button type="button" onclick="zoomDashMap(0.8)" title="Zoom Out"
                  class="tap-spring w-7 h-7 rounded-lg hover:bg-slate-100 text-slate-700 font-bold text-sm flex items-center justify-center cursor-pointer">－</button>
                <button type="button" onclick="resetDashboardMapFilters()" title="Reset View"
                  class="tap-spring w-7 h-7 rounded-lg hover:bg-slate-100 text-slate-600 font-bold text-xs flex items-center justify-center cursor-pointer border-t border-slate-100">↺</button>
              </div>

              <!-- Floating Hover Tooltip -->
              <div id="dash-map-tooltip"
                class="hidden pointer-events-none absolute z-20 bg-slate-900/95 backdrop-blur-sm text-white rounded-xl px-3 py-2 text-[11px] shadow-xl border border-slate-700/80 max-w-[260px]">
              </div>
            </div>

            <!-- Minimal Map Footer Legend -->
            <div class="bg-white px-4 py-2.5 border-t border-slate-100 flex flex-wrap items-center justify-between gap-2 text-[11px] text-slate-500">
              <div class="flex flex-wrap items-center gap-3.5">
                <span class="inline-flex items-center gap-1.5 font-semibold text-slate-700">
                  <span class="w-2.5 h-2.5 rounded-full bg-[#16a34a] ring-2 ring-emerald-200"></span> Win
                </span>
                <span class="inline-flex items-center gap-1.5 font-semibold text-slate-700">
                  <span class="w-2.5 h-2.5 rounded-full bg-[#dc2626] ring-2 ring-rose-200"></span> Lose
                </span>
                <span class="inline-flex items-center gap-1.5 font-semibold text-slate-700">
                  <span class="w-2.5 h-2.5 rounded-full bg-[#f59e0b] ring-2 ring-amber-200"></span> Tie
                </span>
                <span class="text-slate-200">|</span>
                <label class="inline-flex items-center gap-1.5 cursor-pointer font-medium text-slate-600">
                  <input type="checkbox" id="dash-chk-dealers" checked onchange="toggleDashMapLayer('dealers', this.checked)" class="rounded accent-emerald-600" />
                  <span>Dealer Codes</span>
                </label>
              </div>
              <span class="text-[11px] text-slate-400">Scroll to zoom • Drag to pan • Click point to inspect</span>
            </div>
          </div>

          <!-- Right 4 Cols: Minimal Glass Analytics Cards -->
          <div class="lg:col-span-4 space-y-4">

            <!-- Selected Outlet Inspector Card -->
            <div class="rounded-2xl border border-slate-200/80 bg-white overflow-hidden shadow-[0_8px_24px_-14px_rgba(15,23,42,0.08)]">
              <div class="px-4 py-2.5 border-b border-slate-100 flex items-center justify-between">
                <span class="text-xs font-extrabold text-slate-800 flex items-center gap-1.5">
                  <span class="w-2 h-2 rounded-full bg-emerald-500"></span> Outlet Inspector
                </span>
                <span class="text-[10px] font-medium text-slate-400">Selected Point</span>
              </div>
              <div id="dash-outlet-inspector" class="p-4"></div>
            </div>

            <!-- Product Win / Lose Share Bars -->
            <div class="rounded-2xl border border-slate-200/80 bg-white overflow-hidden shadow-[0_8px_24px_-14px_rgba(15,23,42,0.08)]">
              <div class="px-4 py-2.5 border-b border-slate-100 flex items-center justify-between">
                <span class="text-xs font-extrabold text-slate-800">Win / Lose Share (%)</span>
                <span class="text-[10px] font-medium text-slate-400">4 Key Matchups</span>
              </div>
              <div id="dash-product-bars" class="p-4 space-y-3"></div>
            </div>

            <!-- Province Leaderboard -->
            <div class="rounded-2xl border border-slate-200/80 bg-white overflow-hidden shadow-[0_8px_24px_-14px_rgba(15,23,42,0.08)]">
              <div class="px-4 py-2.5 border-b border-slate-100 flex items-center justify-between">
                <span class="text-xs font-extrabold text-slate-800">By Province</span>
                <span class="text-[10px] font-medium text-slate-400">Click to focus</span>
              </div>
              <div class="max-h-[250px] overflow-y-auto">
                <table class="w-full border-collapse text-[11px]">
                  <thead class="sticky top-0 bg-slate-50/95 text-slate-500 font-bold border-b border-slate-100 z-10">
                    <tr>
                      <th class="py-2 px-3 text-left">Province</th>
                      <th class="py-2 px-1 text-center text-emerald-600">W</th>
                      <th class="py-2 px-1 text-center text-rose-600">L</th>
                      <th class="py-2 px-1 text-center text-amber-600">T</th>
                      <th class="py-2 px-2.5 text-center">Win %</th>
                    </tr>
                  </thead>
                  <tbody id="dash-province-tbody"></tbody>
                </table>
              </div>
            </div>

          </div>
        </div>

        <!-- 6. Clean Bottom Mapped Outlets Table -->
        <div class="rounded-2xl border border-slate-200/80 bg-white overflow-hidden shadow-[0_8px_24px_-14px_rgba(15,23,42,0.08)]">
          <div class="px-4 py-3 border-b border-slate-100 flex flex-wrap items-center justify-between gap-2">
            <div class="flex items-center gap-2">
              <span class="text-xs sm:text-sm font-extrabold text-slate-900">Outlet Win / Lose Matrix</span>
              <span id="dash-table-count-badge" class="px-2 py-0.5 rounded-full text-[10px] font-bold bg-emerald-50 text-emerald-700 border border-emerald-200/80">
                34 Outlets
              </span>
            </div>
            <input type="text" id="dash-search-inp" oninput="onDashSearchInput(this.value)"
              placeholder="🔍 Search outlet, dealer, province..."
              class="w-full sm:w-56 rounded-xl bg-slate-50 border border-slate-200/90 px-3 py-1.5 text-xs font-medium text-slate-800 focus:outline-none focus:border-emerald-600 focus:bg-white transition-all" />
          </div>

          <div class="max-h-[340px] overflow-y-auto overflow-x-auto">
            <table class="w-full border-collapse text-xs">
              <thead class="sticky top-0 bg-slate-50/95 text-slate-500 text-[10px] font-bold uppercase tracking-wider border-b border-slate-100 z-10">
                <tr>
                  <th class="py-2.5 px-2.5 text-center">#</th>
                  <th class="py-2.5 px-3 text-left">Outlet</th>
                  <th class="py-2.5 px-2 text-center">Region / Dealer</th>
                  <th class="py-2.5 px-2 text-center">Province</th>
                  <th class="py-2.5 px-2 text-center">GPS</th>
                  <th class="py-2.5 px-2 text-center">CB LITE</th>
                  <th class="py-2.5 px-2 text-center">WATER 500</th>
                  <th class="py-2.5 px-2 text-center">EXPREZ Can</th>
                  <th class="py-2.5 px-2 text-center">WURKZ</th>
                  <th class="py-2.5 px-1.5 text-center text-emerald-600">W</th>
                  <th class="py-2.5 px-1.5 text-center text-rose-600">L</th>
                  <th class="py-2.5 px-2.5 text-center">Result</th>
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
      R1: "#f3faf6",
      R2: "#f8fafc",
      R3: "#f4f9fd",
      R4: "#fdfcf4",
      R5: "#faf6fe",
      R6: "#fff9f2",
      R7: "#f2fbf9",
      R8: "#fdf5f9"
    };

    const PRODUCT_CATEGORIES_MAP = [
      { idx: 0, cat: "BEER",     label: "CB LITE" },
      { idx: 1, cat: "WATER",    label: "CAMBODIA WATER 500ml" },
      { idx: 2, cat: "BEVERAGE", label: "EXPREZ Can" },
      { idx: 3, cat: "BEVERAGE", label: "WURKZ" }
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

      // Short Dealer list filtered by Region
      const dealers = KML_TERRITORIES.dealers
        .filter(([, reg]) => dashState.region === "ALL" || reg === dashState.region)
        .map(([dlr]) => dlr)
        .sort();

      if (dSel) {
        dSel.innerHTML = `<option value="ALL">All</option>` +
          dealers.map(d => `<option value="${escapeAttr(d)}">${escapeAttr(d)}</option>`).join("");
        if (dealers.includes(dashState.dealer)) dSel.value = dashState.dealer;
        else { dashState.dealer = "ALL"; dSel.value = "ALL"; }
      }

      // Short Province list filtered by Region & Dealer
      const provSet = new Set();
      KML_TERRITORIES.dealers.forEach(([dlr, reg, provs]) => {
        if (dashState.region !== "ALL" && reg !== dashState.region) return;
        if (dashState.dealer !== "ALL" && dlr !== dashState.dealer) return;
        provs.forEach(p => provSet.add(p));
      });
      const provList = provSet.size ? [...provSet].sort() : KML_TERRITORIES.provinces.map(p => p[0]).sort();

      if (pSel) {
        pSel.innerHTML = `<option value="ALL">All</option>` +
          provList.map(n => `<option value="${escapeAttr(n)}">${escapeAttr(n)}</option>`).join("");
        if (provList.includes(dashState.province)) pSel.value = dashState.province;
        else { dashState.province = "ALL"; pSel.value = "ALL"; }
      }

      // Short Product list filtered by Category
      const matchingProds = PRODUCT_CATEGORIES_MAP.filter(p => dashState.category === "ALL" || p.cat === dashState.category);
      if (prodSel) {
        prodSel.innerHTML = `<option value="all">All</option>` +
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
      dashState.zoom = Math.min(3.8, Math.max(1.15, Math.min(zx, zy)));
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
      ["dash-region-sel", "dash-cat-sel"].forEach(id => {
        const el = document.getElementById(id);
        if (el) el.value = "ALL";
      });
      const sInp = document.getElementById("dash-search-inp");
      if (sInp) sInp.value = "";
      populateDashCascadingDropdowns();
      refreshMapDashboard();
      showToast("↺ Filters & map view reset");
    }

    function zoomDashMap(factor) {
      const next = Math.min(4.5, Math.max(1.0, dashState.zoom * factor));
      dashState.zoom = next;
      if (next === 1.0) { dashState.panX = 0; dashState.panY = 0; }
      drawInteractiveDashboardMap();
    }

    function toggleDashMapLayer(layer, checked) {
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
        dashState.zoom = Math.max(dashState.zoom, 2.5);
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
          : (dashState.region !== "ALL" ? dashState.region : "65 Dealers");
        badge.textContent = `${scope} • ${filtered.length} / ${allOutlets.length} Outlets`;
      }

      renderDashKpiCards(filtered);
      renderDashMatchupCards(data, allOutlets);
      renderDashOutletInspector(data, allOutlets, filtered);
      renderDashProductBars(filtered);
      renderDashProvinceLeaderboard(allOutlets);
      renderDashOutletTable(filtered);
      drawInteractiveDashboardMap();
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
        <div class="rounded-2xl p-4 border border-slate-200/80 bg-white shadow-[0_6px_20px_-12px_rgba(15,23,42,0.08)] hover:-translate-y-0.5 transition-all duration-300 spring-in stagger-1">
          <div class="text-[10px] font-bold uppercase tracking-wider text-slate-400">Outlets Mapped</div>
          <div class="text-2xl sm:text-3xl font-extrabold text-slate-900 my-1 tabular-nums">${nMapped}</div>
          <div class="w-full bg-slate-100 h-1.5 rounded-full overflow-hidden"><div class="bg-slate-800 h-1.5 rounded-full transition-all duration-700" style="width: 100%"></div></div>
          <div class="text-[11px] text-slate-400 mt-1.5 font-medium">KML GPS Verified</div>
        </div>

        <div onclick="onDashResultChange(dashState.resultFilter === 'Win' ? 'ALL' : 'Win')"
          class="tap-spring rounded-2xl p-4 border ${dashState.resultFilter === 'Win' ? 'border-emerald-500 ring-2 ring-emerald-200' : 'border-slate-200/80'} bg-white shadow-[0_6px_20px_-12px_rgba(15,23,42,0.08)] hover:-translate-y-0.5 transition-all duration-300 cursor-pointer spring-in stagger-1">
          <div class="flex items-center justify-between">
            <span class="text-[10px] font-bold uppercase tracking-wider text-emerald-700">Win Outlets</span>
            <span class="text-[10px] font-extrabold text-emerald-700 bg-emerald-50 px-2 py-0.5 rounded-full">${winPct}%</span>
          </div>
          <div class="text-2xl sm:text-3xl font-extrabold text-[#16a34a] my-1 tabular-nums">${nWin}</div>
          <div class="w-full bg-emerald-100/70 h-1.5 rounded-full overflow-hidden"><div class="bg-[#16a34a] h-1.5 rounded-full transition-all duration-700" style="width: ${winPct}%"></div></div>
          <div class="text-[11px] text-slate-400 mt-1.5 font-medium">CMFB leads</div>
        </div>

        <div onclick="onDashResultChange(dashState.resultFilter === 'Lose' ? 'ALL' : 'Lose')"
          class="tap-spring rounded-2xl p-4 border ${dashState.resultFilter === 'Lose' ? 'border-rose-500 ring-2 ring-rose-200' : 'border-slate-200/80'} bg-white shadow-[0_6px_20px_-12px_rgba(15,23,42,0.08)] hover:-translate-y-0.5 transition-all duration-300 cursor-pointer spring-in stagger-2">
          <div class="flex items-center justify-between">
            <span class="text-[10px] font-bold uppercase tracking-wider text-rose-700">Lose Outlets</span>
            <span class="text-[10px] font-extrabold text-rose-700 bg-rose-50 px-2 py-0.5 rounded-full">${losePct}%</span>
          </div>
          <div class="text-2xl sm:text-3xl font-extrabold text-[#dc2626] my-1 tabular-nums">${nLose}</div>
          <div class="w-full bg-rose-100/70 h-1.5 rounded-full overflow-hidden"><div class="bg-[#dc2626] h-1.5 rounded-full transition-all duration-700" style="width: ${losePct}%"></div></div>
          <div class="text-[11px] text-slate-400 mt-1.5 font-medium">Competitor leads</div>
        </div>

        <div onclick="onDashResultChange(dashState.resultFilter === 'Tie' ? 'ALL' : 'Tie')"
          class="tap-spring rounded-2xl p-4 border ${dashState.resultFilter === 'Tie' ? 'border-amber-500 ring-2 ring-amber-200' : 'border-slate-200/80'} bg-white shadow-[0_6px_20px_-12px_rgba(15,23,42,0.08)] hover:-translate-y-0.5 transition-all duration-300 cursor-pointer spring-in stagger-2">
          <div class="flex items-center justify-between">
            <span class="text-[10px] font-bold uppercase tracking-wider text-amber-700">Tie Outlets</span>
            <span class="text-[10px] font-extrabold text-amber-700 bg-amber-50 px-2 py-0.5 rounded-full">${tiePct}%</span>
          </div>
          <div class="text-2xl sm:text-3xl font-extrabold text-[#d97706] my-1 tabular-nums">${nTie}</div>
          <div class="w-full bg-amber-100/70 h-1.5 rounded-full overflow-hidden"><div class="bg-[#f59e0b] h-1.5 rounded-full transition-all duration-700" style="width: ${tiePct}%"></div></div>
          <div class="text-[11px] text-slate-400 mt-1.5 font-medium">Equal score</div>
        </div>

        <div class="rounded-2xl p-4 bg-gradient-to-br from-[#0f7a3c] to-[#084d25] text-white shadow-md hover:-translate-y-0.5 transition-all duration-300 col-span-2 sm:col-span-1 spring-in stagger-3">
          <div class="text-[10px] font-bold uppercase tracking-wider text-emerald-200">CMFB Win Rate</div>
          <div class="text-2xl sm:text-3xl font-extrabold text-white my-1 tabular-nums">${winPct}%</div>
          <div class="w-full bg-white/20 h-1.5 rounded-full overflow-hidden"><div class="bg-emerald-300 h-1.5 rounded-full transition-all duration-700" style="width: ${winPct}%"></div></div>
          <div class="text-[11px] text-emerald-100/90 mt-1.5 font-medium">Top: WURKZ &amp; EXPREZ</div>
        </div>
      `;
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
          class="tap-spring rounded-2xl p-3.5 border cursor-pointer transition-all duration-300 hover:-translate-y-0.5 ${
            isAllActive ? 'border-[#0d6832] bg-emerald-50/50 ring-1 ring-[#0d6832]/30 shadow-sm' : 'border-slate-200/80 bg-white hover:border-emerald-300'
          }">
          <div class="flex items-center justify-between gap-1 mb-1">
            <span class="text-[10px] font-extrabold uppercase tracking-wider text-emerald-700">All 4 Products</span>
            <span class="text-[11px] font-extrabold text-slate-800">${allPct}% W</span>
          </div>
          <div class="text-xs font-extrabold text-slate-900">Overall Portfolio</div>
          <div class="flex items-center justify-between text-[11px] font-bold pt-2 mt-2 border-t border-slate-100">
            <span class="text-emerald-600">W ${allW}</span>
            <span class="text-rose-600">L ${allL}</span>
            <span class="text-amber-600">T ${allT}</span>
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
            class="tap-spring rounded-2xl p-3.5 border cursor-pointer transition-all duration-300 hover:-translate-y-0.5 ${
              active ? 'border-[#0d6832] bg-emerald-50/50 ring-1 ring-[#0d6832]/30 shadow-sm' : 'border-slate-200/80 bg-white hover:border-emerald-300'
            }">
            <div class="flex items-center justify-between gap-1 mb-1">
              <span class="px-1.5 py-0.5 rounded-md text-[10px] font-extrabold ${
                ownLeads ? 'bg-emerald-50 text-emerald-700' : 'bg-rose-50 text-rose-700'
              }">
                ${c.ownMove} : ${c.compMove}
              </span>
              <span class="text-[10px] font-semibold text-slate-400">Comp Win ${c.win}</span>
            </div>
            <div class="text-xs font-extrabold text-slate-900 truncate">${escapeAttr(m.own)}</div>
            <div class="text-[10.5px] text-slate-400 truncate">vs ${escapeAttr(c.comp)}</div>
            <div class="flex items-center justify-between text-[11px] font-bold pt-2 mt-1.5 border-t border-slate-100">
              <span class="text-emerald-600">W ${w}</span>
              <span class="text-rose-600">L ${l}</span>
              <span class="text-amber-600">T ${t}</span>
              <span class="text-slate-700">${pct}%</span>
            </div>
          </div>
        `;
      });

      el.innerHTML = html;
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
        ? `<span class="px-2.5 py-1 rounded-full text-[11px] font-extrabold bg-emerald-50 text-emerald-700 border border-emerald-200">● WIN</span>`
        : res === "Lose"
          ? `<span class="px-2.5 py-1 rounded-full text-[11px] font-extrabold bg-rose-50 text-rose-700 border border-rose-200">● LOSE</span>`
          : `<span class="px-2.5 py-1 rounded-full text-[11px] font-extrabold bg-amber-50 text-amber-700 border border-amber-200">● TIE</span>`;

      const pairRows = MAP_MATCHUPS.map((m, i) => {
        const v = o.pairs[i];
        const c = data.comparisons[i] || { ownMove: m.tOwnMove, compMove: m.tCompMove, comp: m.comp };
        const pill = v === "W"
          ? `<span class="px-2 py-0.5 rounded-md bg-emerald-50 text-emerald-700 font-extrabold text-[10px]">WIN</span>`
          : v === "L"
            ? `<span class="px-2 py-0.5 rounded-md bg-rose-50 text-rose-700 font-extrabold text-[10px]">LOSE</span>`
            : v === "T"
              ? `<span class="px-2 py-0.5 rounded-md bg-amber-50 text-amber-700 font-extrabold text-[10px]">TIE</span>`
              : `<span class="text-slate-400 text-[10px]">—</span>`;
        return `
          <div class="flex items-center justify-between gap-2 py-1.5 border-b border-slate-100 last:border-b-0 text-xs">
            <div>
              <div class="font-bold text-slate-800">${escapeAttr(m.own)}</div>
              <div class="text-[10px] text-slate-400">vs ${escapeAttr(c.comp)} (${c.ownMove}:${c.compMove})</div>
            </div>
            ${pill}
          </div>
        `;
      }).join("");

      el.innerHTML = `
        <div class="flex items-start justify-between gap-2 pb-3 mb-2 border-b border-slate-100">
          <div>
            <div class="text-sm font-extrabold text-slate-900">${escapeAttr(o.name)}</div>
            <div class="text-[11px] text-slate-500 mt-0.5 flex flex-wrap items-center gap-1.5">
              <span class="px-1.5 py-0.5 rounded bg-slate-100 font-bold text-slate-700 text-[10px]">${escapeAttr(o.region)}-${escapeAttr(o.dealer)}</span>
              <span class="font-semibold text-emerald-700">${escapeAttr(o.province)}</span>
              <span>• ${escapeAttr(o.type)}</span>
            </div>
            <div class="text-[10px] font-mono text-slate-400 mt-1">${o.lat.toFixed(5)}, ${o.lon.toFixed(5)}</div>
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
              <span class="font-bold text-slate-800 group-hover:text-emerald-700 transition-colors">${escapeAttr(m.own)}</span>
              <span class="font-extrabold text-emerald-600 tabular-nums">${wPct}% W</span>
            </div>
            <div class="w-full h-2 rounded-full bg-slate-100 overflow-hidden flex">
              <div class="bg-[#16a34a] h-full transition-all duration-500" style="width:${wPct}%"></div>
              <div class="bg-[#f59e0b] h-full transition-all duration-500" style="width:${tPct}%"></div>
              <div class="bg-[#dc2626] h-full transition-all duration-500" style="width:${lPct}%"></div>
            </div>
            <div class="flex justify-between text-[10px] text-slate-400 mt-1 font-medium">
              <span>Win ${w}</span>
              <span>Tie ${t}</span>
              <span>Lose ${l}</span>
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
            class="border-b border-slate-100/80 cursor-pointer transition-colors ${
              active ? 'bg-emerald-50 font-bold' : 'hover:bg-slate-50'
            } ${p.tot === 0 ? 'opacity-40' : ''}">
            <td class="py-1.5 px-3 text-slate-700">${escapeAttr(p.name)}</td>
            <td class="py-1.5 px-1 text-center font-bold text-emerald-600 tabular-nums">${p.w}</td>
            <td class="py-1.5 px-1 text-center font-bold text-rose-600 tabular-nums">${p.l}</td>
            <td class="py-1.5 px-1 text-center font-bold text-amber-600 tabular-nums">${p.t}</td>
            <td class="py-1.5 px-2.5">
              <div class="w-12 mx-auto h-3.5 bg-slate-100 rounded-full relative overflow-hidden flex items-center justify-center">
                <div class="absolute inset-y-0 left-0 bg-emerald-400/80 rounded-full" style="width:${pct}%;"></div>
                <span class="relative z-10 text-[9px] font-bold text-slate-800">${pct}%</span>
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
        if (v === "W") return `<span class="inline-block w-5 py-0.5 rounded-md bg-emerald-50 text-emerald-700 font-extrabold text-[10px]">W</span>`;
        if (v === "L") return `<span class="inline-block w-5 py-0.5 rounded-md bg-rose-50 text-rose-700 font-extrabold text-[10px]">L</span>`;
        if (v === "T") return `<span class="inline-block w-5 py-0.5 rounded-md bg-amber-50 text-amber-700 font-extrabold text-[10px]">T</span>`;
        return `<span class="text-slate-300">—</span>`;
      };

      const resPill = r => {
        if (r === "Win") return `<span class="px-2 py-0.5 rounded-full bg-emerald-50 text-emerald-700 font-extrabold text-[10px]">● Win</span>`;
        if (r === "Lose") return `<span class="px-2 py-0.5 rounded-full bg-rose-50 text-rose-700 font-extrabold text-[10px]">● Lose</span>`;
        if (r === "Tie") return `<span class="px-2 py-0.5 rounded-full bg-amber-50 text-amber-700 font-extrabold text-[10px]">● Tie</span>`;
        return `<span class="text-slate-400">—</span>`;
      };

      tbody.innerHTML = filtered.map((o, i) => {
        const w = o.pairs.filter(v => v === "W").length;
        const l = o.pairs.filter(v => v === "L").length;
        const isSel = o._idx === dashState.selectedOutletIdx;
        return `
          <tr onclick="selectDashOutlet(${o._idx}, true)"
            class="border-b border-slate-100/80 cursor-pointer transition-colors ${
              isSel ? 'bg-emerald-50/70' : 'hover:bg-slate-50/90'
            }">
            <td class="py-2 px-2.5 text-center font-semibold text-slate-400 tabular-nums">${o._idx + 1}</td>
            <td class="py-2 px-3 font-bold text-slate-800 whitespace-nowrap">${escapeAttr(o.name)}</td>
            <td class="py-2 px-2 text-center">
              <span class="px-1.5 py-0.5 rounded-md bg-slate-100 font-bold text-slate-700 text-[10px]">${escapeAttr(o.region)}-${escapeAttr(o.dealer)}</span>
            </td>
            <td class="py-2 px-2 text-center font-medium text-slate-600">${escapeAttr(o.province)}</td>
            <td class="py-2 px-2 text-center font-mono text-[10.5px] text-slate-400">${o.lat.toFixed(4)}, ${o.lon.toFixed(4)}</td>
            <td class="py-2 px-2 text-center">${cellBadge(o.pairs[0])}</td>
            <td class="py-2 px-2 text-center">${cellBadge(o.pairs[1])}</td>
            <td class="py-2 px-2 text-center">${cellBadge(o.pairs[2])}</td>
            <td class="py-2 px-2 text-center">${cellBadge(o.pairs[3])}</td>
            <td class="py-2 px-1.5 text-center font-bold text-emerald-600">${w}</td>
            <td class="py-2 px-1.5 text-center font-bold text-rose-600">${l}</td>
            <td class="py-2 px-2.5 text-center">${resPill(o._res)}</td>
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

      // Clean minimal canvas background
      ctx.fillStyle = "#eef2f6";
      ctx.fillRect(0, 0, W, H);

      // 1. Cambodia outer border silhouette from Map_KML.kml
      ctx.save();
      ctx.lineJoin = "round";
      ctx.strokeStyle = "#94a3b8";
      ctx.lineWidth = 6 * scale * Math.sqrt(z);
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
          : (hasGeoFilter ? "#f8fafc" : (KML_REGION_TINTS[reg] || "#ffffff"));
        ctx.strokeStyle = isHighlighted ? "#059669" : "#d8e0e8";
        ctx.lineWidth = (isHighlighted ? 2.8 : 1.3) * scale * Math.sqrt(z);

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
      ctx.lineWidth = 2.0 * scale * Math.sqrt(z);
      ctx.setLineDash([10 * scale, 7 * scale]);
      KML_TERRITORIES.provinces.forEach(([pName, rings]) => {
        const selP = dashState.province !== "ALL" && dashState.province === pName;
        if (selP) {
          ctx.save();
          ctx.setLineDash([]);
          ctx.strokeStyle = "#0d6832";
          ctx.lineWidth = 3.5 * scale * Math.sqrt(z);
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

      // 4. Neighbor, Province & Dealer Labels
      ctx.save();
      ctx.fillStyle = "#94a3b8";
      ctx.font = `600 ${Math.round(30 * scale)}px Arial, sans-serif`;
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
        ctx.fillStyle = dashState.province === name ? "#0d6832" : "#94a3b8";
        ctx.font = `600 ${Math.round((small ? 16 : 20) * scale * Math.min(1.25, Math.sqrt(z)))}px Arial, sans-serif`;
        ctx.fillText(name.toUpperCase(), x, y);
      });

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
          ctx.fillStyle = active ? "#065f46" : "rgba(100, 116, 139, 0.72)";
          ctx.font = `bold ${Math.round((active ? 18 : 14) * scale * Math.min(1.2, Math.sqrt(z)))}px Arial, sans-serif`;
          ctx.fillText(dlr, x, y + 17 * scale);
        });
      }
      ctx.restore();

      // 5. City Dots & Labels (drawn below outlet points so small outlet pins stay sharp)
      ctx.save();
      ctx.textAlign = "left";
      ctx.textBaseline = "middle";
      KH_CITIES.forEach(([name, lat, lon, major]) => {
        const [x, y] = toPx(lon, lat);
        ctx.beginPath();
        ctx.arc(x, y, 3.5 * scale, 0, Math.PI * 2);
        ctx.fillStyle = "#475569";
        ctx.fill();
        ctx.font = `${major ? "bold " : ""}${Math.round((major ? 32 : 24) * scale)}px 'Inter', Arial, sans-serif`;
        ctx.lineWidth = 4 * scale;
        ctx.strokeStyle = "rgba(255,255,255,0.92)";
        ctx.strokeText(name, x + 10 * scale, y - 3 * scale);
        ctx.fillStyle = "#334155";
        ctx.fillText(name, x + 10 * scale, y - 3 * scale);
      });
      ctx.restore();

      // 6. Small, Crisp, Minimal Outlet Points (radius ~ 8.5–11.5px at 2048px canvas -> ~6–8px on screen)
      const pal = {
        Win:  { fill: "#16a34a", glow: "rgba(22, 163, 74, 0.24)",  edge: "#ffffff" },
        Lose: { fill: "#dc2626", glow: "rgba(220, 38, 38, 0.24)",  edge: "#ffffff" },
        Tie:  { fill: "#f59e0b", glow: "rgba(245, 158, 11, 0.28)", edge: "#ffffff" }
      };

      const rendered = [];
      filtered.forEach(o => {
        const p = pal[o._res];
        if (!p) return;
        const [x, y] = toPx(o.lon, o.lat);
        const isFocus = o._idx === dashState.selectedOutletIdx || o._idx === dashState.hoveredOutletIdx;
        const rad = (isFocus ? 12.5 : 9.2) * scale * Math.pow(z, 0.25);

        // Soft outer glow ring
        ctx.beginPath();
        ctx.arc(x, y, rad + (isFocus ? 7 : 3.5) * scale, 0, Math.PI * 2);
        ctx.fillStyle = p.glow;
        ctx.fill();

        // Crisp small pin dot with clean white border
        ctx.beginPath();
        ctx.arc(x, y, rad, 0, Math.PI * 2);
        ctx.fillStyle = p.fill;
        ctx.fill();
        ctx.lineWidth = (isFocus ? 3.2 : 2.2) * scale;
        ctx.strokeStyle = isFocus ? "#0f172a" : p.edge;
        ctx.stroke();

        rendered.push({ x, y, r: Math.max(rad + 5 * scale, 14 * scale), outlet: o });
      });
      dashState.renderedBubbles = rendered;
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
          if (dx * dx + dy * dy <= b.r * b.r) return { b, rect };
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

    # 1. Inject or update KML_TERRITORIES constant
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
            '<span>Excel (.xlsx)</span>',
            '<span>Survey &amp; Excel</span>'
        )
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
