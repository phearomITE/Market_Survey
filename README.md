# CMFB Market Survey — Telegram Mini App & Executive Map Platform

Production General Trade (GT) field survey platform, **Sheet 1: Market Improvement Report** generator, and **Commune Choropleth Win/Lose Map** powered 100% by **Cloudflare Workers + Cloudflare D1 + Cloudflare KV** (replacing KoboToolbox & Railway).

## Live Production

- **Telegram Mini App Bot:** [`@Mini_App_Survey_Market_Bot`](https://t.me/Mini_App_Survey_Market_Bot)
- **Cloudflare Workers URL:** https://cmfb-market-survey.cmfb-survey.workers.dev
- **Health Check API:** https://cmfb-market-survey.cmfb-survey.workers.dev/api/health

## Role-Based Access

| Role | Telegram Account | Pages Available |
| :--- | :--- | :--- |
| **Field Users** | All Telegram field reps | **⊕ New Survey** · **🕒 Submission History** (own submissions only) |
| **Admin** | `Ra Phearom` (`5400514256`) | **📊 Generate Report** (Sheet 1 + Multi-Select Product Filter + Excel/PNG + Auto-Fit Map) · **🗺️ Map Dashboard LIVE** |

## Architecture

- **Frontend (`cloudflare/dist/index.html`)**: Responsive Light/Dark Telegram Mini App built for mobile, tablet, and desktop; includes 3× exponential-backoff retry and offline `localStorage` auto-sync queue.
- **Backend & API (`cloudflare/worker.js`)**: Cloudflare Worker serving Edge-cached HTML (`caches.default`), REST API (`/api/health`, `/api/me`, `/api/submissions`, `/api/geo/*`, `/api/admin/survey-bundle`), Telegram Bot Webhook (`/api/telegram/webhook`), and real-time submission alerts.
- **Database (`cloudflare/schema.sql`)**: Cloudflare D1 (`cmfb-market-survey-db`, APAC region) — load-tested to **300 concurrent Saturday users** and **200+ writes/sec** with 100% success rate.
- **Geospatial Assets (`app/web/`)**: Topology-preserving shared-arc KML commune boundaries (`kml_communes.json`, 1,716 communes across 65 dealers) and dissolved territories (`kml_territories.json`).

## Repository Structure

```text
├── cloudflare/          # Production Cloudflare Worker, D1 schema, config, frontend builder & deployer
├── app/                 # Core app modules, web dashboards, KML geo JSON, survey datasets
├── scripts/             # KML shared-arc extractor, survey Excel parser, dashboard generator
├── templates/           # Official Excel report templates
├── tests/               # Automated verification suite
└── docs/                # Reference documentation
```

## Quick Rebuild & Deploy

```powershell
# 1. Rebuild survey data JSON (when updating Excel survey exports)
.\.venv\Scripts\python.exe scripts/build_survey_2026_11_28.py

# 2. Regenerate preview HTMLs
.\.venv\Scripts\python.exe scripts/update_kml_map_dashboard.py

# 3. Build lean Cloudflare production frontend & upload to Cloudflare KV
.\.venv\Scripts\python.exe cloudflare/build_frontend.py
.\.venv\Scripts\python.exe cloudflare/deploy_assets.py
```
