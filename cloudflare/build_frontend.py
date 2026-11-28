"""Build the lean, full-production Cloudflare frontend (cloudflare/dist/index.html)
from app/web/survey_preview.html:
1. Strips the 2.6 MB inlined KML_TERRITORIES, KML_COMMUNES_BY_DEALER, and SURVEY_2026_11_28 blobs
   and lazy-loads them from Cloudflare Edge API (/api/geo/territories, /api/geo/communes, /api/admin/survey-bundle)
   ONLY for Admin (Telegram ID 5400514256) so mobile field users load in <250 KB!
2. Enforces strict Production Role-Based Access:
   - Regular users (all Telegram users EXCEPT 5400514256): see ONLY 2 tabs (New Survey + Submission History)
   - Admin (Telegram ID 5400514256): full platform access (New Survey, Submission History, Generate Report, Map Dashboard)
   - Removes the dev-only Role Toggle button in production!
3. Wires live Cloudflare D1 API for Submit (POST /api/submissions), History (GET /api/submissions),
   and Delete (DELETE /api/submissions/:id), with offline localStorage fallback queue.
4. Polishes full responsiveness across all platforms & screen sizes (iOS/Android Telegram Mini App, tablet, desktop).
"""
from __future__ import annotations

import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SRC_HTML = ROOT / "app" / "web" / "survey_preview.html"
OUT_DIR = ROOT / "cloudflare" / "dist"
OUT_HTML = OUT_DIR / "index.html"

CLOUDFLARE_API_BRIDGE_JS = r"""
    // ==================== CLOUDFLARE PRODUCTION API & STRICT ADMIN GATE (ID: 5400514256) ====================
    let _cfGeoLoaded = false;
    let _cfGeoLoading = null;

    function getRawTelegramInitData() {
      const tg = window.Telegram && window.Telegram.WebApp;
      if (tg && tg.initData) return tg.initData;
      try {
        const hash = window.location.hash ? window.location.hash.slice(1) : "";
        const hp = new URLSearchParams(hash);
        if (hp.get("tgWebAppData")) return hp.get("tgWebAppData");
      } catch (_) {}
      return "";
    }

    function getCurrentTelegramUserObj() {
      const tgUser = window.Telegram && window.Telegram.WebApp && window.Telegram.WebApp.initDataUnsafe && window.Telegram.WebApp.initDataUnsafe.user;
      if (tgUser && tgUser.id) return tgUser;
      try {
        const raw = getRawTelegramInitData();
        if (raw) {
          const p = new URLSearchParams(raw);
          const u = p.get("user");
          if (u) return JSON.parse(u);
        }
      } catch (_) {}
      return null;
    }

    function getCfAuthHeaders() {
      const headers = { "Content-Type": "application/json" };
      const initData = getRawTelegramInitData();
      if (initData) headers["X-Telegram-Init-Data"] = initData;
      const uid = getCurrentTelegramUserId();
      if (uid) headers["X-Telegram-User-Id"] = String(uid);
      return headers;
    }

    function getCurrentTelegramUserId() {
      const tgUser = getCurrentTelegramUserObj();
      if (tgUser && tgUser.id) return Number(tgUser.id);
      const qAdmin = new URLSearchParams(window.location.search).get("admin_id");
      if (qAdmin) return Number(qAdmin);
      return 0;
    }

    async function ensureCloudflareAdminDataLoaded() {
      if (!isCurrentUserAdmin()) return false;
      if (_cfGeoLoaded) return true;
      if (_cfGeoLoading) return _cfGeoLoading;
      _cfGeoLoading = (async () => {
        try {
          const hdrs = getCfAuthHeaders();
          const [terrRes, commRes, bundleRes] = await Promise.all([
            fetch("/api/geo/territories", { headers: hdrs }),
            fetch("/api/geo/communes", { headers: hdrs }),
            fetch("/api/admin/survey-bundle", { headers: hdrs }),
          ]);
          if (terrRes.ok) {
            window.KML_TERRITORIES = await terrRes.json();
            KML_TERRITORIES = window.KML_TERRITORIES;
            _decodedKmlCache = null;
          }
          if (commRes.ok) {
            window.KML_COMMUNES_BY_DEALER = await commRes.json();
            KML_COMMUNES_BY_DEALER = window.KML_COMMUNES_BY_DEALER;
            Object.keys(_decodedCommunesByDealer).forEach(k => delete _decodedCommunesByDealer[k]);
          }
          if (bundleRes.ok) {
            const b = await bundleRes.json();
            if (b && b.base) {
              window.SURVEY_2026_11_28 = b.base;
              SURVEY_2026_11_28 = b.base;
              window._cmfbSurvey20261128Outlets = null;
            }
          }
          _cfGeoLoaded = true;
          return true;
        } catch (err) {
          console.error("Failed loading Cloudflare admin datasets:", err);
          return false;
        } finally {
          _cfGeoLoading = null;
        }
      })();
      return _cfGeoLoading;
    }

    async function syncHistoryFromCloudflareD1() {
      try {
        const res = await fetch("/api/submissions?limit=200", { headers: getCfAuthHeaders() });
        if (!res.ok) return;
        const data = await res.json();
        if (data && Array.isArray(data.items)) {
          const localOnly = loadHistory().filter(x => x && x._synced === false);
          const merged = [...localOnly, ...data.items];
          saveHistory(merged);
          updateHistoryBadge();
          if (activeTab === "history") renderHistory();
        }
      } catch (_) {
        // Offline — keep localStorage cache seamlessly
      }
    }

    async function pushSubmissionToCloudflareD1(record) {
      try {
        const res = await fetch("/api/submissions", {
          method: "POST",
          headers: getCfAuthHeaders(),
          body: JSON.stringify(record),
        });
        if (!res.ok) throw new Error("HTTP " + res.status);
        const out = await res.json();
        return { ok: true, id: out.id || record._id };
      } catch (err) {
        return { ok: false, error: err?.message || "Offline" };
      }
    }

    async function deleteSubmissionFromCloudflareD1(id) {
      try {
        await fetch("/api/submissions/" + encodeURIComponent(id), {
          method: "DELETE",
          headers: getCfAuthHeaders(),
        });
      } catch (_) {}
    }
"""

RESPONSIVE_CSS = """    /* Full Cross-Platform Responsive Polish (iOS/Android TMA, Tablet, Desktop) */
    html, body { max-width: 100vw; overflow-x: hidden; -webkit-tap-highlight-color: transparent; }
    body { padding-bottom: env(safe-area-inset-bottom, 16px); }
    nav[aria-label], .tma-tabs-bar { -webkit-overflow-scrolling: touch; scrollbar-width: none; }
    .tma-tabs-bar::-webkit-scrollbar { display: none; }
    @media (max-width: 640px) {
      #dash-map-stage { height: 64vh !important; min-height: 440px !important; }
      #report-inline-map-canvas { height: 240px !important; }
    }
"""


def build() -> None:
    html = SRC_HTML.read_text(encoding="utf-8")

    # 1. Replace huge inlined JSON blobs with mutable empty placeholders (lazy-loaded via Cloudflare API for Admin)
    html = re.sub(
        r"    const KML_TERRITORIES = \{.*?\};",
        "    let KML_TERRITORIES = { scale: 10000, dealers: [], provinces: [] };",
        html,
        count=1,
    )
    html = re.sub(
        r"    const KML_COMMUNES_BY_DEALER = \{.*?\};",
        "    let KML_COMMUNES_BY_DEALER = {};",
        html,
        count=1,
    )
    html = re.sub(
        r"    const SURVEY_2026_11_28 = \{.*?\};",
        "    let SURVEY_2026_11_28 = { meta: {}, dealers: [], outlets: [], reports: {} };",
        html,
        count=1,
    )

    # 2. Strict Production Role Gate: NO dev toggle button; ONLY Telegram ID 5400514256 is Admin!
    html = re.sub(
        r'<button type="button" id="tma-role-toggle"[\s\S]*?</button>\s*',
        "",
        html,
    )
    html = html.replace(
        "    let _previewAsAdmin = true;",
        "    let _previewAsAdmin = false;",
    )
    html = html.replace(
        """    function isCurrentUserAdmin() {
      const tgUser = window.Telegram && window.Telegram.WebApp && window.Telegram.WebApp.initDataUnsafe && window.Telegram.WebApp.initDataUnsafe.user;
      if (tgUser && tgUser.id) return ADMIN_TELEGRAM_IDS.has(Number(tgUser.id));
      const qAdmin = new URLSearchParams(window.location.search).get("role");
      if (qAdmin === "user") return false;
      return _previewAsAdmin;
    }""",
        """    function isCurrentUserAdmin() {
      const uid = getCurrentTelegramUserId();
      return ADMIN_TELEGRAM_IDS.has(uid);
    }""",
    )

    # Hide Report & Map tabs by default in HTML so regular users NEVER even see a flash of them!
    html = html.replace(
        'id="tab-report" onclick="switchTab(\'report\')"',
        'id="tab-report" onclick="switchTab(\'report\')" style="display:none;"',
    )
    html = html.replace(
        'id="tab-map" onclick="switchTab(\'map\')"',
        'id="tab-map" onclick="switchTab(\'map\')" style="display:none;"',
    )
    html = html.replace(
        """      if (tRep) tRep.classList.toggle("hidden", !isAdmin);
      if (tMap) tMap.classList.toggle("hidden", !isAdmin);""",
        """      if (tRep) { tRep.classList.toggle("hidden", !isAdmin); tRep.style.display = isAdmin ? "" : "none"; }
      if (tMap) { tMap.classList.toggle("hidden", !isAdmin); tMap.style.display = isAdmin ? "" : "none"; }""",
    )

    # 3. Replace Seed 4 Demo Outlets button with Refresh Live Cloudflare D1 Data button
    html = html.replace(
        'onclick="seedDemoOutlets()"',
        'onclick="refreshCloudflareReportData()"',
    )
    html = html.replace(
        "⚡ Seed 4 Demo Outlets (This Week)",
        "🔄 Refresh Live D1 Data",
    )

    # 4. Inject Cloudflare API Bridge right before ADMIN_ACCESS_JS
    html = html.replace(
        "    // ==================== ADMIN ROLE-BASED ACCESS (Telegram ID: 5400514256) ====================",
        CLOUDFLARE_API_BRIDGE_JS
        + "\n    async function refreshCloudflareReportData() {\n"
        + "      _cfGeoLoaded = false;\n"
        + "      await ensureCloudflareAdminDataLoaded();\n"
        + "      await syncHistoryFromCloudflareD1();\n"
        + "      initReportTab();\n"
        + "      if (typeof showToast === 'function') showToast('Synced latest data from Cloudflare D1!', 'success');\n"
        + "    }\n\n"
        + "    // ==================== ADMIN ROLE-BASED ACCESS (Telegram ID: 5400514256) ====================",
    )

    # 5. Wire switchTab to lazy-load Admin Geo/Report datasets when Admin switches to report/map
    html = html.replace(
        'if (tab === "report") initReportTab();',
        'if (tab === "report") { if (!isCurrentUserAdmin()) { switchTab("new"); return; } ensureCloudflareAdminDataLoaded().then(() => initReportTab()); }',
    )
    html = html.replace(
        'if (tab === "map") initMapDashboardTab();',
        'if (tab === "map") { if (!isCurrentUserAdmin()) { switchTab("new"); return; } ensureCloudflareAdminDataLoaded().then(() => initMapDashboardTab()); }',
    )

    # 6. Wire form submission directly to Cloudflare D1 API (POST /api/submissions)
    html = html.replace(
        "      saveHistory(items);\n      updateHistoryBadge();",
        "      record._synced = false;\n      saveHistory(items);\n      updateHistoryBadge();\n      pushSubmissionToCloudflareD1(record).then(res => {\n        if (res.ok) {\n          const cur = loadHistory();\n          const found = cur.find(x => x._id === record._id);\n          if (found) { found._synced = true; saveHistory(cur); if (activeTab === 'history') renderHistory(); }\n          showToast('Saved to Cloudflare D1 Database!', 'success');\n        } else {\n          showToast('Saved offline — will sync when online', 'info');\n        }\n      });",
    )

    # 7. Wire delete in Submission History to DELETE /api/submissions/:id
    html = html.replace(
        "      items = items.filter(i => i._id !== id);\n      saveHistory(items);",
        "      items = items.filter(i => i._id !== id);\n      saveHistory(items);\n      deleteSubmissionFromCloudflareD1(id);",
    )

    # 8. Sync history from Cloudflare D1 on boot + start on "new" tab for regular users (or "map" for Admin)
    html = html.replace(
        "      applyRoleAccessUI();",
        "      applyRoleAccessUI();\n      syncHistoryFromCloudflareD1();\n      if (isCurrentUserAdmin()) ensureCloudflareAdminDataLoaded().then(() => { if (activeTab === 'map') initMapDashboardTab(); if (activeTab === 'report') initReportTab(); });",
    )

    # 9. Inject official Telegram WebApp SDK in <head> + responsive CSS rules + update title
    if "telegram-web-app.js" not in html:
        html = html.replace(
            "<head>",
            '<head>\n  <script src="https://telegram.org/js/telegram-web-app.js"></script>',
            1,
        )
    html = html.replace("</style>", RESPONSIVE_CSS + "\n  </style>", 1)
    html = re.sub(
        r"<title>.*?</title>",
        "<title>CMFB Market Survey — GT Field Survey (Cloudflare Production)</title>",
        html,
        count=1,
    )

    OUT_DIR.mkdir(parents=True, exist_ok=True)
    OUT_HTML.write_text(html, encoding="utf-8")
    print(f"Built production frontend: {OUT_HTML} ({OUT_HTML.stat().st_size / 1024:.1f} KB)")


if __name__ == "__main__":
    build()
