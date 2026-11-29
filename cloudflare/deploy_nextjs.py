"""Upload Next.js static export (frontend/out/) to Cloudflare KV and verify live assets."""
from __future__ import annotations

import json
import re
import urllib.parse
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
OUT_DIR = ROOT / "frontend" / "out"
BASE_URL = "https://cmfb-market-survey.cmfb-survey.workers.dev"
ADMIN_HEADERS = {"X-Telegram-User-Id": "5400514256", "User-Agent": "Mozilla/5.0"}
PUBLIC_HEADERS = {"User-Agent": "Mozilla/5.0"}


def main() -> None:
    files = [
        f
        for f in sorted(OUT_DIR.rglob("*"))
        if f.is_file()
        and (f.name == "index.html" or f.relative_to(OUT_DIR).as_posix().startswith("_next/"))
    ]
    print(f"Uploading {len(files)} Next.js static files to Cloudflare KV...")
    for f in files:
        key = f.relative_to(OUT_DIR).as_posix()
        url = f"{BASE_URL}/api/admin/kv/{urllib.parse.quote(key, safe='/')}"
        req = urllib.request.Request(url, data=f.read_bytes(), method="PUT", headers=ADMIN_HEADERS)
        with urllib.request.urlopen(req, timeout=30) as resp:
            if resp.status != 200:
                raise RuntimeError(f"Failed uploading {key}: HTTP {resp.status}")
    print(f"Uploaded all {len(files)} files successfully!")

    # Verify live HTML, CSS, JS, and API endpoints
    def fetch_bytes(path: str) -> tuple[int, str, bytes]:
        req = urllib.request.Request(f"{BASE_URL}{path}", headers=PUBLIC_HEADERS)
        with urllib.request.urlopen(req, timeout=30) as r:
            return r.status, r.headers.get("Content-Type", ""), r.read()

    st_html, _, html_b = fetch_bytes("/")
    html = html_b.decode("utf-8")
    css_m = re.search(r"/_next/static/css/[^\"' ]+\.css", html)
    js_m = re.search(r"/_next/static/chunks/[^\"' ]+\.js", html)
    assert css_m and js_m, "Missing _next/static CSS or JS references in index.html"

    st_css, ct_css, b_css = fetch_bytes(css_m.group(0))
    st_js, ct_js, b_js = fetch_bytes(js_m.group(0))
    _, _, b_health = fetch_bytes("/api/health")
    _, _, b_rep = fetch_bytes("/api/reports/summary?dealer=ALL")
    _, _, b_comp = fetch_bytes("/api/reports/compliance")

    print(f"LIVE /        : HTTP {st_html} ({len(html_b)} bytes)")
    print(f"LIVE CSS      : HTTP {st_css} ({ct_css}, {len(b_css)} bytes)")
    print(f"LIVE JS       : HTTP {st_js} ({ct_js}, {len(b_js)} bytes)")
    print(f"LIVE HEALTH   : {json.loads(b_health)}")
    print(f"LIVE REPORT   : totalOutlets={json.loads(b_rep)['totalOutlets']}")
    print(f"LIVE COMPLY   : {json.loads(b_comp)['kpi']}")
    assert st_html == 200 and st_css == 200 and st_js == 200


if __name__ == "__main__":
    main()
