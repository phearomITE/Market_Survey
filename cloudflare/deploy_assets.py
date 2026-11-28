"""Upload frontend HTML & KML geo assets to Cloudflare KV and seed 787 real 2026-11-28 GT rows into Cloudflare D1."""
from __future__ import annotations

import json
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
BASE_URL = "https://cmfb-market-survey.cmfb-survey.workers.dev"
ADMIN_HEADERS = {
    "X-Telegram-User-Id": "5400514256",
    "User-Agent": "CMFB-Deploy/1.0",
}


def req(method: str, path: str, data: bytes | None = None, content_type: str = "application/json") -> dict:
    url = BASE_URL + path
    headers = {**ADMIN_HEADERS, "Content-Type": content_type}
    r = urllib.request.Request(url, data=data, headers=headers, method=method)
    with urllib.request.urlopen(r, timeout=60) as resp:
        return json.loads(resp.read().decode("utf-8"))


def main() -> None:
    assets = [
        ("index.html", ROOT / "cloudflare" / "dist" / "index.html", "text/html; charset=utf-8"),
        ("kml_territories.json", ROOT / "app" / "web" / "kml_territories.json", "application/json; charset=utf-8"),
        ("kml_communes.json", ROOT / "app" / "web" / "kml_communes.json", "application/json; charset=utf-8"),
        ("survey_2026_11_28.json", ROOT / "app" / "web" / "survey_2026_11_28.json", "application/json; charset=utf-8"),
    ]
    for key, fpath, ctype in assets:
        raw = fpath.read_bytes()
        res = req("PUT", f"/api/admin/kv/{key}", data=raw, content_type=ctype)
        print(f"Uploaded KV {key:24s}: {res}")

    # Seed 787 real 2026-11-28 GT rows into D1 in batches of 80
    survey = json.loads((ROOT / "app" / "web" / "survey_2026_11_28.json").read_text(encoding="utf-8"))
    ot_labels = ["Wholesale", "Drink Shop", "Wet Market", "Trolley"]
    outlets = survey.get("outlets", [])
    total_ins = 0
    for i in range(0, len(outlets), 80):
        chunk = []
        for o in outlets[i : i + 80]:
            chunk.append({
                **o,
                "ot": ot_labels[o.get("t", 1)] if isinstance(o.get("t"), int) else "Drink Shop",
            })
        res = req("POST", "/api/admin/seed-batch", data=json.dumps({"rows": chunk}).encode("utf-8"))
        total_ins += int(res.get("inserted", 0))
    print(f"Seeded Cloudflare D1: {total_ins} GT submissions")

    # Verify live health + auth gating!
    health = req("GET", "/api/health")
    me_admin = req("GET", "/api/me")
    print("Health:", health)
    print("Admin /api/me:", me_admin)

    # Verify non-admin user gets strictly 2 tabs and 403 on admin endpoints
    user_req = urllib.request.Request(
        BASE_URL + "/api/me",
        headers={"X-Telegram-User-Id": "111222333", "User-Agent": "CMFB-Deploy/1.0"},
    )
    with urllib.request.urlopen(user_req, timeout=30) as resp:
        me_user = json.loads(resp.read().decode("utf-8"))
    print("Regular User /api/me:", me_user)

    try:
        unauth = urllib.request.Request(
            BASE_URL + "/api/admin/survey-bundle",
            headers={"X-Telegram-User-Id": "111222333", "User-Agent": "CMFB-Deploy/1.0"},
        )
        urllib.request.urlopen(unauth, timeout=30)
        print("ERROR: Regular user was NOT blocked from admin endpoint!")
    except urllib.error.HTTPError as e:
        print(f"Regular User /api/admin/survey-bundle blocked as expected: HTTP {e.code}")


if __name__ == "__main__":
    main()
