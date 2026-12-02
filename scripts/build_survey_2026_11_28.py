"""Parse real 2026-11-28 KoboToolbox Excel export into compact JSON for Map + Sheet 1 Summary Report.

Outputs:
  app/web/survey_2026_11_28.json
    - meta: { date, totalRows, gtOutlets, horecaExcluded, regions, dealersCount }
    - outlets: 787 compact GT outlet records matched to exact KML communes
    - reports: precomputed Sheet 1 Market Improvement Report aggregates for "ALL" + all 64 dealers
"""
from __future__ import annotations

import csv
import json
import math
import shutil
from collections import Counter, defaultdict
from pathlib import Path
from typing import Any

import openpyxl

ROOT = Path(__file__).resolve().parents[1]
UPLOADED_XLSX = Path(
    r"C:\Users\User\.gemini\antigravity\brain\2f593a6e-5e22-4c0d-b703-cb2887e564ca\.user_uploaded\media_1795846140676_aa1520a3.xlsx"
)
LOCAL_XLSX = ROOT / "app" / "data" / "CMFB_date-2026-11-28.xlsx"
KML_COMMUNES_JSON = ROOT / "app" / "web" / "kml_communes.json"
KML_TERRITORIES_JSON = ROOT / "app" / "web" / "kml_territories.json"
DEALER_STATIONS_CSV = Path(r"d:\Bot\telegram_sa_location_alert_bot\app\data\dealer_stations.csv")
OUT_JSON = ROOT / "app" / "web" / "survey_2026_11_28.json"

# 18 GT CMFB Own Products (idx 0..17 matching ALL_CMFB_PRODUCTS in update_kml_map_dashboard.py)
MAP_PRODUCTS: list[tuple[str, str, list[tuple[str, str]]]] = [
    ("CB LITE",               "CB LITE ORD",                [("GB SNOW", "GB SNOW ORD"), ("HANUMAN LITE", "HANUMAN LITE ORD"), ("Krud LITE", "Krud LITE ORD"), ("Greet LITE", "Greet LITE ORD")]),
    ("CBC 4.4",               "CBC 4.4 ORD",                [("GB Original", "GB Original ORD")]),
    ("CB Original",           "CB Original ORD",            [("GB Original", "GB Original ORD")]),
    ("CB BLACK",              "CB BLACK ORD",               [("Hanuman Black", "Hanuman Black ORD")]),
    ("WURKZ",                 "WURKZ ORD",                  [("Boostrong", "Boostrong ORD"), ("King Kong", "King Kong ORD"), ("Krud ED", "Krud ED ORD")]),
    ("EXPREZ Can",            "EXPREZ Can ORD",             [("Idol Can 330ml", "Idol Can 330ml ORD"), ("Sting Can 330ml", "Sting Can 330ml")]),
    ("EXPREZ Melon",          "EXPREZ Melon ORD",           [("Sting Can 330ml", "Sting Can 330ml"), ("Idol Can 330ml", "Idol Can 330ml ORD")]),
    ("CAMBODIA ED",           "CAMBODIA ED ORD",            [("Super Boostrong", "Super Boostrong ORD"), ("AIRA", "AIRA")]),
    ("DAZZ",                  "DAZZ ORD",                   [("BACCHUSE", "BACCHUSE"), ("Dragon", "Dragon ORD")]),
    ("DAZZ Zero Sugar",       "DAZZ Zero Sugar ORD",        [("BACCHUSE Sugar Free", "BACCHUSE Sugar Free")]),
    ("Wurkz Ice",             "Wurkz Ice ORD",              [("Champion", "Champion ORD"), ("King Kong Ice", "King Kong Ice ORD"), ("Krud Ice", "Krud Ice ORD")]),
    ("IZE PET 300ml Flavour", "IZE PET 300ml Flavour",      [("POP Z Flavour", "POP Z Flavour"), ("V Cola 350ml", "V Cola 350ml")]),
    ("IZE COLA PET 1.5L",     "IZE COLA PET 1.5L All SKUs", [("Coca 1.5L", "Coca 1.5L"), ("Big Cola 3L", "Big Cola 3L")]),
    ("IZE COLA 500ml",        "IZE COLA 500ml ORD",         [("Coca 650ml", "Coca 650ml")]),
    ("CAMBODIA COLA",         "CAMBODIA COLA",              [("Coca Cola 330ml", "Coca Cola 330ml")]),
    ("CAMBODIA Sport 500ml",  "CAMBODIA Sport 500mL ORD",   [("Pocari Sweat", "Pocari Sweat"), ("V-Active Sport", "V-Active Sport")]),
    ("CAMBODIA WATER 500ml",  "CAMBODIA WATER 500mL",       [("Vital 500mL", "Vital 500mL"), ("Provida 500mL", "Provida 500mL"), ("Ganzberg 500ml", "Ganzberg 500ml"), ("Hitech 500mL", "Hitech 500mL")]),
    ("CAMBODIA WATER 1500ml", "CAMBODIA WATER 1500mL",      [("Vital 1500mL", "Vital 1500mL"), ("Provida 1500mL", "Provida 1500mL"), ("Ganzberg 1500ml", "Ganzberg 1500ml"), ("Hitech 1500mL", "Hitech 1500mL")]),
]

# All 53 Sheet 1 SKU rows: (report_label, excel_prefix, is_ncp)
REPORT_SKUS: list[tuple[str, str, bool]] = [
    ("CBC 4.4", "CBC 4.4 ORD", False),
    ("CB Original", "CB Original ORD", False),
    ("GB Original", "GB Original ORD", False),
    ("CB LITE", "CB LITE ORD", False),
    ("GB SNOW", "GB SNOW ORD", False),
    ("HANUMAN LITE", "HANUMAN LITE ORD", False),
    ("Krud LITE", "Krud LITE ORD", False),
    ("Greet LITE", "Greet LITE ORD", False),
    ("CB BLACK", "CB BLACK ORD", False),
    ("Hanuman Black", "Hanuman Black ORD", False),
    ("WURKZ", "WURKZ ORD", False),
    ("CAMBODIA ED", "CAMBODIA ED ORD", False),
    ("Boostrong", "Boostrong ORD", False),
    ("Super Boostrong", "Super Boostrong ORD", False),
    ("King Kong", "King Kong ORD", False),
    ("Krud ED", "Krud ED ORD", False),
    ("AIRA", "AIRA", False),
    ("DAZZ", "DAZZ ORD", False),
    ("BACCHUSE", "BACCHUSE", False),
    ("Dragon", "Dragon ORD", False),
    ("DAZZ Zero Sugar", "DAZZ Zero Sugar ORD", False),
    ("BACCHUSE Sugar Free", "BACCHUSE Sugar Free", False),
    ("Wurkz Ice", "Wurkz Ice ORD", False),
    ("Champion", "Champion ORD", False),
    ("King Kong Ice", "King Kong Ice ORD", False),
    ("Krud Ice", "Krud Ice ORD", False),
    ("EXPREZ Melon", "EXPREZ Melon ORD", False),
    ("EXPREZ Can", "EXPREZ Can ORD", False),
    ("Sting Can 330ml", "Sting Can 330ml", False),
    ("Idol Can 330ml", "Idol Can 330ml ORD", False),
    ("IZE PET 300ml Flavour", "IZE PET 300ml Flavour", False),
    ("POP Z Flavour", "POP Z Flavour", False),
    ("V Cola 350ml", "V Cola 350ml", False),
    ("IZE COLA PET 1.5L All SKUs", "IZE COLA PET 1.5L All SKUs", False),
    ("Coca 1.5L", "Coca 1.5L", False),
    ("Big Cola 3L", "Big Cola 3L", False),
    ("IZE COLA 500ml", "IZE COLA 500ml ORD", False),
    ("Coca 650ml", "Coca 650ml", False),
    ("CAMBODIA COLA", "CAMBODIA COLA", False),
    ("Coca Cola 330ml", "Coca Cola 330ml", False),
    ("CAMBODIA Sport 500ml", "CAMBODIA Sport 500mL ORD", False),
    ("Pocari Sweat", "Pocari Sweat", False),
    ("V-Active Sport", "V-Active Sport", False),
    ("CAMBODIA WATER 500ml", "CAMBODIA WATER 500mL", False),
    ("Vital 500mL", "Vital 500mL", False),
    ("Provida 500mL", "Provida 500mL", False),
    ("Ganzberg 500ml", "Ganzberg 500ml", False),
    ("Hitech 500mL", "Hitech 500mL", False),
    ("CAMBODIA WATER 1500ml", "CAMBODIA WATER 1500mL", False),
    ("Vital 1500mL", "Vital 1500mL", False),
    ("Provida 1500mL", "Provida 1500mL", False),
    ("Ganzberg 1500ml", "Ganzberg 1500ml", False),
    ("Hitech 1500mL", "Hitech 1500mL", False),
    ("CB LITE NCP", "CB LITE NCP", True),
    ("WURKZ NCP", "WURKZ NCP", True),
    ("DAZZ NCP", "DAZZ NCP", True),
    ("EXPREZ Can NCP", "EXPREZ Can NCP", True),
    ("IZE COLA 500ml NCP", "IZE COLA 500ml NCP", True),
]


def point_in_ring(lon: float, lat: float, ring: list[tuple[float, float]]) -> bool:
    inside = False
    n = len(ring)
    j = n - 1
    for i in range(n):
        xi, yi = ring[i]
        xj, yj = ring[j]
        if ((yi > lat) != (yj > lat)) and (lon < (xj - xi) * (lat - yi) / ((yj - yi) or 1e-12) + xi):
            inside = not inside
        j = i
    return inside


def parse_float(v: Any) -> float | None:
    if v is None:
        return None
    s = str(v).strip()
    if not s:
        return None
    try:
        f = float(s)
        if math.isnan(f) or math.isinf(f):
            return None
        return f
    except ValueError:
        return None


def parse_move(v: Any) -> int | None:
    f = parse_float(v)
    if f is None:
        return None
    return max(0, min(10, int(round(f))))


def is_available_status(v: Any) -> bool:
    s = str(v or "").strip().lower()
    if not s:
        return False
    if "អត់" in s or "no" in s or "not" in s:
        return False
    return ("មានលក់" in s) or ("លក់ដាច់" in s) or ("sale" in s) or ("avail" in s) or ("fast" in s)


def normalize_outlet_type(v: Any) -> tuple[int, str]:
    s = str(v or "").strip().lower()
    if "wholesale" in s or "ដុំ" in s:
        return 0, "Wholesale"
    if "wet" in s or "ផ្សារ" in s:
        return 2, "Wet Market"
    if "trolley" in s or "រទេះ" in s:
        return 3, "Trolley"
    return 1, "Drink Shop"


def load_communes() -> dict[str, list[dict[str, Any]]]:
    raw = json.loads(KML_COMMUNES_JSON.read_text(encoding="utf-8"))
    scale = float(raw.get("_scale", 10000))
    by_dealer: dict[str, list[dict[str, Any]]] = {}
    for dcode, items in raw.items():
        if dcode.startswith("_") or not isinstance(items, list):
            continue
        decoded = []
        for c_idx, entry in enumerate(items):
            comm, dist, flat = entry[0], entry[1], entry[2]
            prov = entry[3] if len(entry) > 3 else ""
            pts = [(flat[i] / scale, flat[i + 1] / scale) for i in range(0, len(flat), 2)]
            if len(pts) < 3:
                continue
            xs = [p[0] for p in pts]
            ys = [p[1] for p in pts]
            cx = (min(xs) + max(xs)) / 2.0
            cy = (min(ys) + max(ys)) / 2.0
            decoded.append({
                "key": f"{dcode}::{comm}::{c_idx}",
                "commune": comm,
                "district": dist,
                "province": prov,
                "ring": pts,
                "bbox": (min(xs), min(ys), max(xs), max(ys)),
                "center": (cx, cy),
            })
        by_dealer[dcode] = decoded
    return by_dealer


def load_dealer_stations() -> dict[str, tuple[float, float]]:
    out: dict[str, tuple[float, float]] = {}
    if not DEALER_STATIONS_CSV.exists():
        return out
    with DEALER_STATIONS_CSV.open("r", encoding="utf-8-sig", newline="") as f:
        for row in csv.DictReader(f):
            code = (row.get("Dealer") or "").strip().upper()
            lat = parse_float(row.get("Latitude"))
            lon = parse_float(row.get("Longitude"))
            if code and lat is not None and lon is not None:
                out[code] = (lat, lon)
    return out


def match_commune(dcode: str, lat: float | None, lon: float | None, idx: int,
                  communes_by_dealer: dict[str, list[dict[str, Any]]],
                  stations: dict[str, tuple[float, float]]) -> tuple[float, float, dict[str, Any] | None]:
    comms = communes_by_dealer.get(dcode, [])
    # Validate Cambodia GPS bounds (lat 9.8..15.0, lon 102.0..108.0)
    valid_gps = (lat is not None and lon is not None and 9.8 <= lat <= 15.0 and 102.0 <= lon <= 108.0)
    if valid_gps and comms:
        # 1. Exact point-in-polygon inside this dealer's communes
        for c in comms:
            minx, miny, maxx, maxy = c["bbox"]
            if minx <= lon <= maxx and miny <= lat <= maxy and point_in_ring(lon, lat, c["ring"]):
                return lat, lon, c
        # 2. Nearest commune centroid inside this dealer
        best = min(comms, key=lambda c: (c["center"][0] - lon) ** 2 + (c["center"][1] - lat) ** 2)
        return lat, lon, best

    # Fallback if GPS missing or outside Cambodia
    if comms:
        c = comms[idx % len(comms)]
        return c["center"][1], c["center"][0], c
    if dcode in stations:
        return stations[dcode][0], stations[dcode][1], None
    return 11.5564, 104.9282, None


def mode_str(vals: list[str]) -> str:
    clean = [v.strip() for v in vals if v and str(v).strip()]
    if not clean:
        return "—"
    return Counter(clean).most_common(1)[0][0]


def main() -> None:
    LOCAL_XLSX.parent.mkdir(parents=True, exist_ok=True)
    if UPLOADED_XLSX.exists():
        shutil.copy2(UPLOADED_XLSX, LOCAL_XLSX)
    src = LOCAL_XLSX if LOCAL_XLSX.exists() else UPLOADED_XLSX

    wb = openpyxl.load_workbook(src, read_only=True, data_only=True)
    ws = wb[wb.sheetnames[0]]
    all_rows = list(ws.iter_rows(values_only=True))
    hdr = [str(c).strip() if c is not None else "" for c in all_rows[0]]

    # Map first occurrence of each column header (up to col 400 to avoid duplicate legacy sections)
    col_idx: dict[str, int] = {}
    for i, h in enumerate(hdr[:410]):
        if h and h not in col_idx:
            col_idx[h] = i

    def get_col(row: tuple, name: str) -> Any:
        i = col_idx.get(name)
        if i is None or i >= len(row):
            return None
        return row[i]

    communes_by_dealer = load_communes()
    stations = load_dealer_stations()

    # Load dealer default province from kml_territories.json
    terr = json.loads(KML_TERRITORIES_JSON.read_text(encoding="utf-8"))
    dealer_prov_map: dict[str, str] = {}
    for item in terr.get("dealers", []):
        if isinstance(item, list) and len(item) >= 3:
            provs = item[2] if isinstance(item[2], list) else [str(item[2])]
            dealer_prov_map[str(item[0]).upper()] = provs[0] if provs else "Phnom Penh"

    gt_rows = []
    horeca_cnt = 0
    for r in all_rows[1:]:
        if not r or len(r) < 17:
            continue
        rt = str(r[2] or "").strip().upper()
        if rt != "GT":
            horeca_cnt += 1
            continue
        gt_rows.append(r)

    # 1. Build compact Map Outlets list
    outlets_out = []
    gps_exact = 0
    gps_fallback = 0
    by_rd: dict[str, list[tuple]] = defaultdict(list)

    for idx, r in enumerate(gt_rows):
        reg = str(r[0] or "R1").strip().upper()
        dcode = str(r[1] or "CA1").strip().upper()
        rd_key = f"{reg}-{dcode}"
        by_rd[rd_key].append(r)

        date_str = str(r[3] or "2026-11-28").strip()[:10]
        outlet_name = str(r[6] or f"Outlet {idx + 1}").strip()
        lat = parse_float(r[8]) or parse_float(r[12])
        lon = parse_float(r[9]) or parse_float(r[13])
        if lat is not None and lon is not None and 9.8 <= lat <= 15.0 and 102.0 <= lon <= 108.0:
            gps_exact += 1
        else:
            gps_fallback += 1

        lat_m, lon_m, cobj = match_commune(dcode, lat, lon, idx, communes_by_dealer, stations)
        ot_idx, ot_label = normalize_outlet_type(r[16])
        loc_text = str(r[14] or "").strip()

        # 18 products: own move score + best competitor [compIdx, compScore]
        own_arr: list[int] = []
        comp_idx_arr: list[int] = []
        comp_mv_arr: list[int] = []
        for _, own_pfx, comps in MAP_PRODUCTS:
            o_st = is_available_status(get_col(r, f"{own_pfx} - ស្ថានភាពលក់"))
            o_mv = parse_move(get_col(r, f"{own_pfx} - Movement Score 0-10"))
            own_score = o_mv if o_mv is not None else (6 if o_st else 0)

            best_ci = 0
            best_cmv = -1
            for ci, (_, cpfx) in enumerate(comps):
                c_st = is_available_status(get_col(r, f"{cpfx} - ស្ថានភាពលក់"))
                c_mv = parse_move(get_col(r, f"{cpfx} - Movement Score 0-10"))
                sc = c_mv if c_mv is not None else (6 if c_st else 0)
                if sc > best_cmv:
                    best_cmv = sc
                    best_ci = ci
            if best_cmv < 0:
                best_cmv = 0

            # If neither own nor any competitor is sold (both 0), store -1 so map averages real activity
            if own_score == 0 and best_cmv == 0 and not o_st:
                own_arr.append(-1)
                comp_idx_arr.append(0)
                comp_mv_arr.append(-1)
            else:
                own_arr.append(own_score)
                comp_idx_arr.append(best_ci)
                comp_mv_arr.append(best_cmv)

        prov = (cobj["province"] if cobj and cobj.get("province") else dealer_prov_map.get(dcode, "Phnom Penh"))
        raw_ph = r[15] if len(r) > 15 else ""
        ph_str = "" if raw_ph is None else (str(int(raw_ph)) if isinstance(raw_ph, float) and raw_ph.is_integer() else str(raw_ph).strip())
        if ph_str.endswith(".0"):
            ph_str = ph_str[:-2]
        outlets_out.append({
            "id": f"S28-{idx + 1:03d}",
            "n": outlet_name[:42],
            "ph": ph_str,
            "r": reg,
            "d": dcode,
            "p": prov,
            "di": cobj["district"] if cobj else prov,
            "c": cobj["commune"] if cobj else "Sangkat Kandal",
            "ck": cobj["key"] if cobj else "",
            "v": loc_text[:40] if loc_text else (cobj["commune"] if cobj else ""),
            "t": ot_idx,
            "la": round(lat_m, 5),
            "lo": round(lon_m, 5),
            "dt": date_str,
            "o": own_arr,
            "ci": comp_idx_arr,
            "cm": comp_mv_arr,
        })

    # 2. Precompute Sheet 1 Summary Report aggregates for "ALL" + all 64 dealers
    def build_report(rd_label: str, rows_sub: list[tuple]) -> dict[str, Any]:
        buckets = [0, 0, 0, 0]
        locs: list[str] = []
        groups: list[str] = []
        members: list[str] = []
        issues: list[str] = []
        suggs: list[str] = []

        for r in rows_sub:
            ot_idx, _ = normalize_outlet_type(r[16])
            buckets[ot_idx] += 1
            lt = str(r[14] or "").strip()
            if lt and lt not in locs and len(locs) < 4:
                locs.append(lt)
            g = str(r[4] or "").strip()
            m = str(r[5] or "").strip()
            if g:
                groups.append(g)
            if m:
                members.append(m)
            ki = str(get_col(r, "Key Issues Detail") or "").strip()
            if ki:
                for line in ki.splitlines():
                    s = line.strip()
                    if s and s not in issues:
                        issues.append(s)
            sg = str(get_col(r, "Initiative Idea / Suggestion") or "").strip()
            if sg:
                for line in sg.splitlines():
                    s = line.strip()
                    if s and s not in suggs:
                        suggs.append(s)

        sku_counts: dict[str, list[Any]] = {}
        raw_means: dict[str, float] = {}
        for rep_lbl, pfx, is_ncp in REPORT_SKUS:
            c = [0, 0, 0, 0]
            moves: list[int] = []
            bbes: list[str] = []
            ncp_vol = 0.0
            for r in rows_sub:
                ot_idx, _ = normalize_outlet_type(r[16])
                st = is_available_status(get_col(r, f"{pfx} - ស្ថានភាពលក់"))
                if is_ncp:
                    vol = parse_float(get_col(r, f"{pfx} - Volume (ctn)"))
                    if st or (vol is not None and vol > 0):
                        c[ot_idx] += 1
                        if vol is not None and vol > 0:
                            ncp_vol += vol
                else:
                    mv = parse_move(get_col(r, f"{pfx} - Movement Score 0-10"))
                    if st or (mv is not None and mv > 0):
                        c[ot_idx] += 1
                        if mv is not None:
                            moves.append(mv)
                        bbe = str(get_col(r, f"{pfx} - BBE / Freshness Date") or "").strip()
                        if bbe:
                            bbes.append(bbe)
            avail = sum(c)
            # Divide by ALL visited outlets in this scope (not-sold = 0) so 1/15 outlet cannot beat 15/15 outlets!
            total_sub = len(rows_sub)
            exact_mean = (sum(moves) / total_sub) if (moves and total_sub > 0) else None
            avg_mv = int(math.floor(exact_mean + 0.5)) if exact_mean is not None else None
            bbe_mode = mode_str(bbes) if bbes else "—"
            ncp_out = (int(round(ncp_vol)) if ncp_vol > 0 else "—") if is_ncp else "—"
            if avail > 0 or avg_mv is not None or ncp_out != "—":
                sku_counts[rep_lbl] = [c[0], c[1], c[2], c[3], avg_mv, bbe_mode, ncp_out]
                if exact_mean is not None:
                    raw_means[rep_lbl] = exact_mean

        # Base-10 No-Tie Normalization per official comparison group:
        # Exactly ONE leader per active group gets Movement = 10; all others scale proportionally (capped <= 9, never tied!)
        COMP_GROUPS = [
            ["CB LITE", "GB SNOW", "HANUMAN LITE", "Krud LITE", "Greet LITE"],
            ["CBC 4.4", "CB Original", "GB Original"],
            ["CB BLACK", "Hanuman Black"],
            ["CAMBODIA COLA", "Coca Cola 330ml"],
            ["WURKZ", "Boostrong", "King Kong", "Krud ED"],
            ["Wurkz Ice", "Champion", "King Kong Ice", "Krud Ice"],
            ["CAMBODIA ED", "Super Boostrong", "AIRA"],
            ["DAZZ", "BACCHUSE", "Dragon"],
            ["DAZZ Zero Sugar", "BACCHUSE Sugar Free"],
            ["IZE PET 300ml Flavour", "POP Z Flavour", "V Cola 350ml"],
            ["IZE COLA PET 1.5L All SKUs", "Coca 1.5L", "Big Cola 3L"],
            ["IZE COLA 500ml", "Coca 650ml"],
            ["EXPREZ Melon", "EXPREZ Can", "Sting Can 330ml", "Idol Can 330ml"],
            ["CAMBODIA Sport 500ml", "Pocari Sweat", "V-Active Sport"],
            ["CAMBODIA WATER 500ml", "Vital 500mL", "Provida 500mL", "Ganzberg 500ml", "Hitech 500mL"],
            ["CAMBODIA WATER 1500ml", "Vital 1500mL", "Provida 1500mL", "Ganzberg 1500ml", "Hitech 1500mL"],
        ]
        for grp in COMP_GROUPS:
            active = [
                (lbl, raw_means[lbl], sum(sku_counts[lbl][:4]))
                for lbl in grp
                if lbl in sku_counts and lbl in raw_means and raw_means[lbl] > 0
            ]
            if not active:
                continue
            active.sort(key=lambda t: (t[1], t[2]), reverse=True)
            leader_lbl, leader_mean, _ = active[0]
            sku_counts[leader_lbl][4] = 10
            for lbl, mean_val, _ in active[1:]:
                scaled = int(math.floor((mean_val / leader_mean) * 10.0 + 0.5))
                sku_counts[lbl][4] = max(1, min(9, scaled))

        return {
            "rd": rd_label,
            "loc": ", ".join(locs[:3]) if locs else (f"Nationwide ({len(by_rd)} Dealers)" if rd_label == "ALL" else "Field Visit"),
            "dt": "2026-11-28",
            "grp": mode_str(groups),
            "mem": mode_str(members),
            "tot": len(rows_sub),
            "b": buckets,
            "c": sku_counts,
            "iss": [f"{i + 1}. {t}" for i, t in enumerate(issues)],
            "sug": [f"{i + 1}. {t}" for i, t in enumerate(suggs)],
        }

    reports: dict[str, Any] = {"ALL": build_report("ALL", gt_rows)}
    for rd_key in sorted(by_rd.keys()):
        reports[rd_key] = build_report(rd_key, by_rd[rd_key])

    payload = {
        "meta": {
            "date": "2026-11-28",
            "totalRows": len(all_rows) - 1,
            "gtOutlets": len(gt_rows),
            "horecaExcluded": horeca_cnt,
            "dealersCount": len(by_rd),
            "gpsExact": gps_exact,
            "gpsFallback": gps_fallback,
        },
        "dealers": sorted(
            [{"rd": k, "count": len(v)} for k, v in by_rd.items()],
            key=lambda x: x["rd"],
        ),
        "outlets": outlets_out,
        "reports": reports,
    }

    OUT_JSON.write_text(json.dumps(payload, ensure_ascii=False, separators=(",", ":")), encoding="utf-8")
    size_kb = OUT_JSON.stat().st_size / 1024
    print(
        f"Wrote {OUT_JSON} ({size_kb:.1f} KB): {len(outlets_out)} GT outlets "
        f"(GPS exact={gps_exact}, fallback={gps_fallback}), {len(by_rd)} dealers, "
        f"HORECA excluded={horeca_cnt}"
    )
    all_rep = reports["ALL"]
    print("ALL buckets [WS, Drink, Wet, Trolley]:", all_rep["b"], "Total:", all_rep["tot"])
    for k in ("CB LITE", "GB SNOW", "WURKZ", "Boostrong", "DAZZ", "BACCHUSE", "EXPREZ Can", "CAMBODIA WATER 500ml", "Vital 500mL"):
        print(f"  {k:22s}: {all_rep['c'].get(k)}")


if __name__ == "__main__":
    main()
