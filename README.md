# CMFB Market Survey & Executive Intelligence Platform

Serverless General Trade (GT) Market Survey Telegram Mini App & Executive Analytics Platform for **Chip Mong FoodBev (CMFB)** running **100% on Cloudflare Workers + Cloudflare D1 (APAC) + Cloudflare KV** — engineered for 200–300 concurrent Saturday field reps, featuring a live Cambodia Commune Win/Lose Choropleth Map, 2-column Market Improvement Reports (`Excel .xlsx` & `PNG`), 2-sheet raw data template exports, Dealer Summary Compliance tracking, and automated Saturday 11:00 AM Missing-Summary Telegram alerts.

**Live Production:** https://cmfb-market-survey.cmfb-survey.workers.dev · **Telegram Mini App:** `@Mini_App_Survey_Market_Bot` · Zero cold starts · Zero Railway / KoboToolbox dependencies

---

## System Architecture

```mermaid
flowchart LR
  subgraph Field["Telegram Mini App (200–300 Field Reps)"]
    TG["@Mini_App_Survey_Market_Bot"]
    Form["New Survey + Submission History<br/>(Auto-clear Sat 15:00 ICT)"]
  end

  subgraph Admin["Executive Admin Portal (ID: 5400514256)"]
    Rep["Generate Report<br/>(Sheet 1 + Excel/PNG + Data Template)"]
    Map["Map Dashboard LIVE<br/>(Leaflet KML Commune Choropleth)"]
    Sum["Summary Status<br/>(64-Dealer Compliance Tracker)"]
  end

  subgraph Edge["Cloudflare Edge (raphearom077@gmail.com)"]
    W["Cloudflare Worker<br/>cmfb-market-survey"]
    D1[("Cloudflare D1 (APAC)<br/>submissions & schedules")]
    KV[("Cloudflare KV<br/>index.html, KML & baseline JSON")]
    Cron["Saturday 11:00 AM ICT Cron<br/>(0 4 * * 6)"]
  end

  TG --> Form -->|"POST /api/submissions (3x retry + offline queue)"| W
  Admin -->|"GET/PUT /api/admin/* & /api/geo/*"| W
  W <--> D1
  W <--> KV
  Cron --> W
  W -->|"Missing Summary Alerts & /pin"| TG
```

---

## Core Capabilities

| Module | Highlights |
| :--- | :--- |
| **GT Field Survey Mini App** | Strict role-gated mobile survey for field reps (`New Survey` + `Submission History` only), 52 GT SKU checks (`Coca 650ml` optional), GPS capture, 3x exponential-backoff retry, offline `localStorage` queue, and **per-user Submission History auto-clear every Saturday at 15:00 PM (ICT / UTC+7)**. |
| **Generate Market Improvement Report** | Executive 2-column report (`787` GT outlets across `64` dealers), Multi-Select Dealer Filter with batch Excel/PNG export, inline editable **Location of Visit**, **Move /10-only** inline SKU editor, 2-button (`Filter Own Products` + `Delete`) **CMFB vs Competitor Product Movement** counting strictly competitor-winning outlets (`compMove > ownMove`), weekly **`Don't` ↔ `No Compromise`** alternation, and editable/deletable Khmer **បញ្ហាទីផ្សារ & បញ្ហាត្រូវដោះស្រាយ**. |
| **Map Dashboard `LIVE`** | Interactive Leaflet Cambodia **Commune Win/Lose Choropleth Map** across 1,716 KML communes with official Khmer Commune/District/Province labels (`សង្កាត់ភ្នំពេញថ្មី`, etc.), bold Crimson (`<5` Emergency) / Amber (`5–7` Critical) / Emerald (`8–10` Normal) zones, Multi-Select Region/Dealer/Province/Category/Product filters, and Top 3 Emergency callouts. |
| **2-Sheet Data Template Export (`.xlsx`)** | One-click **`Market_Survey_Data_<date>.xlsx`** export from both Map Dashboard and Generate Report: **Sheet 1 (`Product Summary`, 23 columns)** + **Sheet 2 (`Outlet Details`, 8 columns with real `Phone Number Outlet` and summary-only rows excluded)**. |
| **Summary Status Compliance** | Dedicated 3rd Admin view tracking **Completed**, **Partial**, and **Missing** `បញ្ហាទីផ្សារ & បញ្ហាត្រូវដោះស្រាយ` across all 64 dealers with Region/Status/Search filters, one-click `Open Report ↗` jump, and CSV export. |
| **Telegram Bot & 11:00 AM Cron** | 24/7 Cloudflare webhook for `@Mini_App_Survey_Market_Bot` with `/pin` & `/share` group topic launcher cards, `Schedule Presentation` parser, `/check_summary`, `/stats`, and automated Saturday 11:00 AM ICT missing-summary reminders to field reps and Admin. |

---

## Repository Structure

```text
Market_Survey_Git/
├── cloudflare/                   # Production Serverless Stack (Cloudflare Workers + D1 + KV)
│   ├── worker.js                 # Edge API, D1 CRUD, Telegram webhook, Saturday Cron & KV router
│   ├── build_frontend.py         # Production frontend builder (Lucide SVG UI, Role Gate, D1 sync, SheetJS export)
│   ├── schema.sql                # Cloudflare D1 SQLite schema & indexes (submissions, presentation_schedules)
│   ├── deploy_assets.py          # Batch KV asset uploader
│   └── dist/index.html           # Compiled production frontend deployed to Cloudflare KV
├── app/
│   ├── data/                     # Source GT survey Excel (CMFB_date-2026-11-28.xlsx)
│   ├── web/                      # Base survey HTML + precomputed JSON (survey_2026_11_28.json, kml_communes.json, kml_territories.json)
│   └── Logo/                     # Chip Mong FoodBev brand assets
├── scripts/
│   ├── build_survey_2026_11_28.py # Excel → JSON aggregator (787 GT outlets, phone numbers, official competitor matchups)
│   └── extract_kml_map.py        # KML → 1,716 Khmer commune polygons & dealer territory extractor
├── templates/
│   └── template_general.xlsx     # Official CMFB Market Improvement Report Excel template
├── frontend/                     # Optional Next.js 15 + Shadcn UI + Framer Motion v2 workspace
├── backend/                      # Optional FastAPI + MongoDB Atlas v2 API workspace
└── README.md
```

---

## Telegram Bot & Admin Commands (`@Mini_App_Survey_Market_Bot`)

| Command | Role | Description |
| :--- | :---: | :--- |
| `/start` / `/survey` | All Users | Launch the CMFB Market Survey Telegram Mini App (`New Survey` & `Submission History` for field reps; 3 Executive tabs for Admin `5400514256`). |
| `/pin` | Group / Topic | Posts and automatically pins a **`📋 Open Market Survey`** Direct Mini App launcher card in the current group or topic. |
| `/share` | Group / Private | Posts a forwardable **`📋 Open Market Survey`** launcher card without pinning. |
| `Schedule Presentation ...` | Admin | Saves the weekly presentation dealer schedule to Cloudflare D1 and arms the Saturday **11:00 AM ICT** Missing-Summary alert. |
| `/check_summary` | Admin | Immediately runs the Missing-Summary check (`បញ្ហាទីផ្សារ & បញ្ហាត្រូវដោះស្រាយ`) and sends bilingual EN + KM alerts. |
| `/stats` | Admin | Returns live Cloudflare D1 submission totals and top active dealers for the latest survey date. |

---

## Official CMFB vs Competitor Product Matchups

| CMFB Own Product | Official Competitors |
| :--- | :--- |
| **CB LITE** | GB SNOW · HANUMAN LITE · Krud LITE · Greet LITE |
| **CBC 4.4 / CB Original** | GB Original |
| **CB BLACK** | Hanuman Black |
| **WURKZ** | Boostrong · King Kong · Krud ED |
| **Wurkz Ice** | Champion · King Kong Ice · Krud Ice |
| **CAMBODIA ED** | Super Boostrong · AIRA |
| **DAZZ / DAZZ Zero Sugar** | BACCHUSE · Dragon / BACCHUSE Sugar Free |
| **EXPREZ Can / EXPREZ Melon** | Sting Can 330ml · Idol Can 330ml |
| **CAMBODIA COLA** | Coca Cola 330ml |
| **IZE PET 300ml / 500ml / 1.5L** | POP Z Flavour · V Cola 350ml / Coca 650ml / Coca 1.5L · Big Cola 3L |
| **CAMBODIA Sport 500ml** | Pocari Sweat · V-Active Sport |
| **CAMBODIA WATER 500ml / 1500ml** | Vital · Provida · Ganzberg · Hitech |

---

## Cloudflare Deployment & Verification

### 1. Rebuild Datasets & Frontend
```powershell
# Rebuild 2026-11-28 survey JSON (phone numbers + official competitor matchups)
.\.venv\Scripts\python.exe scripts/build_survey_2026_11_28.py

# Build production frontend (cloudflare/dist/index.html)
.\.venv\Scripts\python.exe cloudflare/build_frontend.py

# Syntax-check Worker ES module
node --check cloudflare/worker.js
```

### 2. Deploy Frontend to Cloudflare KV (Zero Downtime)
```powershell
.\.venv\Scripts\python.exe -c "import urllib.request, pathlib; req = urllib.request.Request('https://cmfb-market-survey.cmfb-survey.workers.dev/api/admin/kv/index.html', data=pathlib.Path('cloudflare/dist/index.html').read_bytes(), method='PUT', headers={'X-Telegram-User-Id': '5400514256', 'Content-Type': 'text/html; charset=utf-8', 'User-Agent': 'Mozilla/5.0'}); print(urllib.request.urlopen(req).read().decode())"
```

### 3. Live Endpoints & Performance
- **Admin Dashboard**: `https://cmfb-market-survey.cmfb-survey.workers.dev/?admin_id=5400514256`
- **Field Mini App**: `https://cmfb-market-survey.cmfb-survey.workers.dev/`
- **Health Check**: `https://cmfb-market-survey.cmfb-survey.workers.dev/api/health`
- **Verified Load Capacity**: `300/300` concurrent `GET /` (0 errors) · `100/100` concurrent D1 `POST /api/submissions` in `0.49s` (`p50 = 151ms`, `p95 = 191ms`).
