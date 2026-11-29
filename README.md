# CMFB Market Survey — Full-Stack v2 Platform

Clean, production-ready architecture for **Chip Mong FoodBev (CMFB)** General Trade (GT) Market Survey, Executive Market Improvement Reports, Commune Win/Lose Map Dashboard, and Dealer Summary Compliance Tracker.

## Architecture

```
Market_Survey_Git/
├── frontend/        # Next.js (App Router) + TypeScript + TailwindCSS + Shadcn UI + Framer Motion + Lucide Icons
├── backend/         # FastAPI (Python REST API) + MongoDB Atlas (Motor) + openpyxl Excel Export + Telegram Bot Webhook
├── cloudflare/      # Active Cloudflare Workers + D1 + KV production deployment (https://cmfb-market-survey.cmfb-survey.workers.dev)
├── app/             # Source survey datasets (survey_2026_11_28.json, KML territories/communes, CMFB Logo)
├── templates/       # Official Excel report template (template_general.xlsx)
└── scripts/         # Data & KML extraction scripts
```

## Quick Start (Local Development)

### 1. Backend (FastAPI + MongoDB Atlas)
```powershell
copy backend\.env.example backend\.env
# Paste your MongoDB Atlas URI in backend\.env (optional — falls back to local JSON/memory if unset)
.\.venv\Scripts\python.exe -m uvicorn app.main:app --app-dir backend --reload --port 8000
```
Open interactive Swagger API docs: `http://127.0.0.1:8000/docs`

### 2. Frontend (Next.js + Shadcn UI + Framer Motion)
```powershell
cd frontend
copy .env.local.example .env.local
npm install
npm run dev
```
- **Admin Dashboard (`5400514256`)**: `http://localhost:3000/?admin_id=5400514256` (Generate Report, Map Dashboard LIVE, Summary Status)
- **Field Rep View**: `http://localhost:3000/?admin_id=100001` (New Survey, Submission History)
