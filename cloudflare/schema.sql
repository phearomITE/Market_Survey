-- CMFB Market Survey — Cloudflare D1 Production Schema (GT Field Survey)
CREATE TABLE IF NOT EXISTS submissions (
  id TEXT PRIMARY KEY,
  report_date TEXT NOT NULL,
  region TEXT NOT NULL,
  dealer TEXT NOT NULL,
  report_type TEXT NOT NULL DEFAULT 'GT',
  group_no TEXT DEFAULT '',
  member_no TEXT DEFAULT '',
  outlet_name TEXT NOT NULL,
  outlet_type TEXT NOT NULL DEFAULT 'Drink Shop',
  is_new_outlet TEXT DEFAULT '',
  phone TEXT DEFAULT '',
  location_text TEXT DEFAULT '',
  lat REAL,
  lon REAL,
  province TEXT DEFAULT '',
  district TEXT DEFAULT '',
  commune TEXT DEFAULT '',
  commune_key TEXT DEFAULT '',
  key_issues TEXT DEFAULT '',
  suggestions TEXT DEFAULT '',
  payload_json TEXT NOT NULL DEFAULT '{}',
  map_scores_json TEXT DEFAULT '',
  telegram_user_id INTEGER DEFAULT 0,
  telegram_username TEXT DEFAULT '',
  telegram_full_name TEXT DEFAULT '',
  created_at TEXT NOT NULL DEFAULT (datetime('now')),
  updated_at TEXT NOT NULL DEFAULT (datetime('now'))
);

CREATE INDEX IF NOT EXISTS idx_submissions_date ON submissions(report_date);
CREATE INDEX IF NOT EXISTS idx_submissions_date_rd ON submissions(report_date, region, dealer);
CREATE INDEX IF NOT EXISTS idx_submissions_user ON submissions(telegram_user_id, created_at DESC);
CREATE INDEX IF NOT EXISTS idx_submissions_commune ON submissions(commune_key);

-- Weekly Presentation Schedule (for 11:00 AM Missing-Summary Alert System)
CREATE TABLE IF NOT EXISTS presentation_schedules (
  schedule_date TEXT PRIMARY KEY,
  raw_text TEXT NOT NULL,
  dealers_json TEXT NOT NULL,
  alert_sent_at TEXT DEFAULT '',
  created_by INTEGER DEFAULT 5400514256,
  created_at TEXT NOT NULL DEFAULT (datetime('now'))
);
