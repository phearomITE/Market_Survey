"""Geometry, basemap, and sample dataset helpers for Sheet 2 ('Own Win-Lose Map').

Aligned 1:1 with the 4 head-to-head matchups from Sheet 1's
'CMFB vs Competitor Product Movement' card:
  1. CB LITE (7)            vs GB SNOW (10)       -> Competitor Win = 18 / 34
  2. CAMBODIA WATER 500ml(7) vs Vital 500mL (10)  -> Competitor Win = 21 / 34
  3. EXPREZ Can (10)        vs Idol Can 330ml (8) -> Competitor Win = 17 / 34 (Own Win = 17, Move 10:8)
  4. WURKZ (10)             vs Boostrong (9)      -> Competitor Win = 17 / 34 (Own Win = 17, Move 10:9)
"""
from __future__ import annotations

import json
import random
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

LON0, LON1 = 102.0, 107.9
LAT0, LAT1 = 10.0, 15.0
IMG_W, IMG_H = 2048, 1760

FONT_DIR = Path(r"C:\Windows\Fonts")
NAME_FIX = {"Ratanakiri Province": "Ratanakiri"}

CITIES = [
    ("Phnom Penh", 11.5564, 104.9282, True),
    ("Siem Reap", 13.3633, 103.8564, False),
    ("Battambang", 13.0957, 103.2022, False),
    ("Sihanoukville", 10.6093, 103.5296, False),
    ("Kampot", 10.6104, 104.1815, False),
    ("Kampong Cham", 11.9934, 105.4635, False),
    ("Kratie", 12.4881, 106.0188, False),
    ("Stung Treng", 13.5259, 105.9683, False),
    ("Kampong Thom", 12.7112, 104.8887, False),
    ("Banlung", 13.7394, 106.9873, False),
    ("Svay Rieng", 11.0877, 105.7993, False),
    ("Takeo", 10.9908, 104.7850, False),
    ("Pursat", 12.5388, 103.9192, False),
]

SKIP_PROVINCE_LABEL = {"Phnom Penh", "Kep", "Pailin"}

MATCHUP_SPECS = [
    {"own": "CB LITE", "short": "CB LITE", "comp": "GB SNOW", "own_move": 7, "comp_move": 10, "comp_win": 18, "own_win": 14, "tie": 2},
    {"own": "CAMBODIA WATER 500ml", "short": "WATER 500", "comp": "Vital 500mL", "own_move": 7, "comp_move": 10, "comp_win": 21, "own_win": 11, "tie": 2},
    {"own": "EXPREZ Can", "short": "EXPREZ Can", "comp": "Idol Can 330ml", "own_move": 10, "comp_move": 8, "comp_win": 13, "own_win": 19, "tie": 2, "sheet1_win_col": 17},
    {"own": "WURKZ", "short": "WURKZ", "comp": "Boostrong", "own_move": 10, "comp_move": 9, "comp_win": 12, "own_win": 20, "tie": 2, "sheet1_win_col": 17},
]

PAIRS = [m["short"] for m in MATCHUP_SPECS]


def to_px(lon: float, lat: float) -> tuple[float, float]:
    return ((lon - LON0) / (LON1 - LON0) * IMG_W, (LAT1 - lat) / (LAT1 - LAT0) * IMG_H)


def load_provinces(path: Path) -> list[dict]:
    gj = json.loads(path.read_text(encoding="utf-8"))
    out = []
    for f in gj["features"]:
        name = NAME_FIX.get(f["properties"]["shapeName"], f["properties"]["shapeName"])
        g = f["geometry"]
        polys = g["coordinates"] if g["type"] == "MultiPolygon" else [g["coordinates"]]
        rings = [p[0] for p in polys]
        out.append({"name": name, "rings": rings})
    out.sort(key=lambda p: p["name"])
    return out


def dp_simplify(pts: list[list[float]], tol: float) -> list[list[float]]:
    if len(pts) < 4:
        return pts
    keep = [False] * len(pts)
    keep[0] = keep[-1] = True
    stack = [(0, len(pts) - 1)]
    while stack:
        a, b = stack.pop()
        ax, ay = pts[a][0], pts[a][1]
        bx, by = pts[b][0], pts[b][1]
        dx, dy = bx - ax, by - ay
        den = (dx * dx + dy * dy) or 1e-12
        best, idx = 0.0, -1
        for i in range(a + 1, b):
            t = ((pts[i][0] - ax) * dx + (pts[i][1] - ay) * dy) / den
            t = max(0.0, min(1.0, t))
            px, py = ax + t * dx, ay + t * dy
            d = (pts[i][0] - px) ** 2 + (pts[i][1] - py) ** 2
            if d > best:
                best, idx = d, i
        if best > tol * tol and idx > 0:
            keep[idx] = True
            stack.append((a, idx))
            stack.append((idx, b))
    return [p for p, k in zip(pts, keep) if k]


def export_web_geometry(provs: list[dict], path: Path, tol: float = 0.012) -> int:
    data = []
    n = 0
    for p in provs:
        rings = []
        for r in p["rings"]:
            s = dp_simplify([[x, y] for x, y in r], tol)
            flat = []
            for x, y in s:
                flat += [round(x * 100), round(y * 100)]
            n += len(s)
            rings.append(flat)
        data.append([p["name"], rings])
    path.write_text(json.dumps(data, separators=(",", ":"), ensure_ascii=False), encoding="utf-8")
    return n


def point_in_ring(lon: float, lat: float, ring) -> bool:
    inside = False
    j = len(ring) - 1
    for i in range(len(ring)):
        xi, yi = ring[i][0], ring[i][1]
        xj, yj = ring[j][0], ring[j][1]
        if (yi > lat) != (yj > lat) and lon < (xj - xi) * (lat - yi) / ((yj - yi) or 1e-12) + xi:
            inside = not inside
        j = i
    return inside


def ring_centroid(ring) -> tuple[float, float, float]:
    a = cx = cy = 0.0
    for i in range(len(ring) - 1):
        x0, y0 = ring[i][0], ring[i][1]
        x1, y1 = ring[i + 1][0], ring[i + 1][1]
        cr = x0 * y1 - x1 * y0
        a += cr
        cx += (x0 + x1) * cr
        cy += (y0 + y1) * cr
    a *= 0.5
    if abs(a) < 1e-12:
        return ring[0][0], ring[0][1], 0.0
    return cx / (6 * a), cy / (6 * a), abs(a)


def province_of(lon: float, lat: float, provs: list[dict]) -> str:
    best, best_area = "Outside Cambodia", None
    for p in provs:
        for r in p["rings"]:
            if point_in_ring(lon, lat, r):
                area = ring_centroid(r)[2]
                if best_area is None or area < best_area:
                    best, best_area = p["name"], area
    return best


def _font(name: str, size: int) -> ImageFont.FreeTypeFont:
    for cand in (name, "arial.ttf"):
        try:
            return ImageFont.truetype(str(FONT_DIR / cand), size)
        except OSError:
            continue
    return ImageFont.load_default()


def _spaced(draw, xy, text, font, fill, spacing, anchor_center=True):
    widths = [draw.textlength(c, font=font) for c in text]
    total = sum(widths) + spacing * (len(text) - 1)
    x, y = xy
    if anchor_center:
        x -= total / 2
    for c, w in zip(text, widths):
        draw.text((x, y), c, font=font, fill=fill, anchor="lm")
        x += w + spacing


def _dashed(draw, p0, p1, fill, width, dash=14, gap=9, phase=0.0):
    x0, y0 = p0
    x1, y1 = p1
    L = ((x1 - x0) ** 2 + (y1 - y0) ** 2) ** 0.5
    if L == 0:
        return phase
    ux, uy = (x1 - x0) / L, (y1 - y0) / L
    pos = -phase
    while pos < L:
        s, e = max(pos, 0), min(pos + dash, L)
        if e > s:
            draw.line([(x0 + ux * s, y0 + uy * s), (x0 + ux * e, y0 + uy * e)], fill=fill, width=width)
        pos += dash + gap
    return (pos - L) % (dash + gap)


def render_basemap(provs: list[dict], out_path: Path) -> None:
    bg = (232, 236, 240)
    img = Image.new("RGB", (IMG_W, IMG_H), bg)
    d = ImageDraw.Draw(img)

    # Outer silhouette halo
    for p in provs:
        for r in p["rings"]:
            pts = [to_px(x, y) for x, y in r]
            d.polygon(pts, fill=(104, 114, 126), outline=(104, 114, 126), width=8)
    for p in provs:
        for r in p["rings"]:
            d.polygon([to_px(x, y) for x, y in r], fill=(252, 253, 254))

    # Province dashed borders
    for p in provs:
        for r in p["rings"]:
            phase = 0.0
            pts = [to_px(x, y) for x, y in r]
            for a, b in zip(pts, pts[1:]):
                phase = _dashed(d, a, b, (148, 158, 170), 3, phase=phase)

    f_city = _font("times.ttf", 33)
    f_cityb = _font("timesbd.ttf", 42)
    f_nb = _font("arial.ttf", 36)

    for text, lon, lat in [
        ("THAILAND", 102.68, 14.32),
        ("LAOS", 105.0, 14.86),
        ("VIETNAM", 107.45, 12.1),
        ("GULF OF THAILAND", 102.95, 10.25),
    ]:
        x, y = to_px(lon, lat)
        _spaced(d, (x, y), text, f_nb, (148, 156, 166), 8)

    for p in provs:
        if p["name"] in SKIP_PROVINCE_LABEL:
            continue
        ring = max(p["rings"], key=lambda r: ring_centroid(r)[2])
        cx, cy, area = ring_centroid(ring)
        x, y = to_px(cx, cy)
        small = area < 0.12
        font = _font("arial.ttf", 21 if small else 28)
        _spaced(d, (x, y), p["name"].upper(), font, (126, 136, 148), 3 if small else 5)

    for name, lat, lon, major in CITIES:
        x, y = to_px(lon, lat)
        d.ellipse([x - 5, y - 5, x + 5, y + 5], fill=(52, 58, 66))
        f = f_cityb if major else f_city
        d.text((x + 12, y - 6), name, font=f, fill=(32, 38, 46), anchor="lm",
               stroke_width=4, stroke_fill=(255, 255, 255))
        d.text((x + 12, y - 6), name, font=f, fill=(32, 38, 46), anchor="lm")

    # Top-right card: Head-to-head Movement Summary matching uploaded image
    cx0, cy0, cx1, cy1 = 1130, 28, 2018, 336
    d.rounded_rectangle([cx0, cy0, cx1, cy1], radius=16, fill=(255, 255, 255), outline=(13, 104, 50), width=3)
    d.rounded_rectangle([cx0, cy0, cx1, cy0 + 54], radius=16, fill=(13, 104, 50))
    d.rectangle([cx0, cy0 + 36, cx1, cy0 + 54], fill=(13, 104, 50))
    d.text(((cx0 + cx1) / 2, cy0 + 27), "CMFB vs Competitor Product Movement",
           font=_font("arialbd.ttf", 26), fill=(255, 255, 255), anchor="mm")

    # Subheader row
    hy = cy0 + 76
    d.text((cx0 + 22, hy), "CMFB", font=_font("arialbd.ttf", 20), fill=(71, 85, 105), anchor="lm")
    d.text((cx0 + 345, hy), "Movement", font=_font("arialbd.ttf", 20), fill=(71, 85, 105), anchor="mm")
    d.text((cx0 + 520, hy), "Competitor", font=_font("arialbd.ttf", 20), fill=(71, 85, 105), anchor="mm")
    d.text((cx0 + 690, hy), "Comp. Win", font=_font("arialbd.ttf", 20), fill=(71, 85, 105), anchor="mm")
    d.text((cx0 + 815, hy), "Status", font=_font("arialbd.ttf", 20), fill=(71, 85, 105), anchor="mm")
    d.line([(cx0 + 16, hy + 18), (cx1 - 16, hy + 18)], fill=(226, 232, 240), width=2)

    for idx, m in enumerate(MATCHUP_SPECS):
        ry = hy + 46 + idx * 48
        if idx % 2 == 0:
            d.rounded_rectangle([cx0 + 12, ry - 18, cx1 - 12, ry + 20], radius=8, fill=(241, 248, 244))
        d.text((cx0 + 22, ry), m["own"], font=_font("arialbd.ttf", 21), fill=(13, 104, 50), anchor="lm")
        own_win = m["own_move"] > m["comp_move"]
        oc = (11, 128, 67) if own_win else (229, 57, 53)
        cc = (229, 57, 53) if own_win else (11, 128, 67)
        d.text((cx0 + 318, ry), str(m["own_move"]), font=_font("arialbd.ttf", 23), fill=oc, anchor="rm")
        d.text((cx0 + 345, ry), ":", font=_font("arialbd.ttf", 22), fill=(100, 116, 139), anchor="mm")
        d.text((cx0 + 372, ry), str(m["comp_move"]), font=_font("arialbd.ttf", 23), fill=cc, anchor="lm")
        d.text((cx0 + 520, ry), m["comp"], font=_font("arial.ttf", 21), fill=(30, 41, 59), anchor="mm")
        s1_win = m.get("sheet1_win_col", m["comp_win"])
        d.text((cx0 + 690, ry), str(s1_win), font=_font("arialbd.ttf", 22), fill=(23, 57, 75), anchor="mm")
        badge_bg = (214, 240, 222) if own_win else (249, 217, 217)
        badge_fg = (11, 128, 67) if own_win else (198, 40, 40)
        badge_txt = "WIN" if own_win else "LOSE"
        d.rounded_rectangle([cx0 + 768, ry - 15, cx0 + 862, ry + 16], radius=8, fill=badge_bg)
        d.text((cx0 + 815, ry), badge_txt, font=_font("arialbd.ttf", 19), fill=badge_fg, anchor="mm")

    # Bottom-right Legend Card
    lx0, ly0 = IMG_W - 620, IMG_H - 308
    d.rounded_rectangle([lx0, ly0, IMG_W - 28, IMG_H - 28], radius=16, fill=(255, 255, 255), outline=(40, 44, 52), width=3)
    d.text((lx0 + 26, ly0 + 36), "Geospatial Bubble Legend (34 Outlets)", font=_font("arialbd.ttf", 24), fill=(15, 23, 42), anchor="lm")
    for i, (label, fill, edge) in enumerate([
        ("Win  — CMFB leads (EXPREZ Can / WURKZ)", (46, 160, 67), (17, 94, 38)),
        ("Lose — Competitor leads (GB SNOW / Vital)", (192, 57, 43), (120, 22, 22)),
        ("Tie  — Equal product movement score", (245, 180, 0), (165, 108, 0)),
    ]):
        cy = ly0 + 94 + i * 62
        d.ellipse([lx0 + 26, cy - 22, lx0 + 70, cy + 22], fill=fill + (95,), outline=edge, width=4)
        d.ellipse([lx0 + 36, cy - 12, lx0 + 60, cy + 12], fill=fill, outline=edge, width=3)
        d.text((lx0 + 86, cy), label, font=_font("arial.ttf", 21), fill=(30, 41, 59), anchor="lm")

    img.save(out_path, optimize=True)


_TOWNS = [
    ("Phnom Penh", 11.556, 104.928, 10, 0.065),
    ("Kandal", 11.45, 105.02, 4, 0.09),
    ("Kampong Cham", 11.99, 105.46, 3, 0.075),
    ("Takeo", 10.99, 104.78, 2, 0.075),
    ("Kampot", 10.61, 104.18, 2, 0.065),
    ("Siem Reap", 13.36, 103.86, 3, 0.075),
    ("Battambang", 13.10, 103.20, 3, 0.075),
    ("Sihanoukville", 10.62, 103.52, 2, 0.045),
    ("Kratie", 12.52, 106.03, 2, 0.08),
    ("Kampong Thom", 12.71, 104.89, 1, 0.015),
    ("Prey Veng", 11.48, 105.32, 1, 0.015),
    ("Svay Rieng", 11.09, 105.80, 1, 0.015),
]
_TYPES = ["Wholesale"] * 4 + ["Drink Shop"] * 23 + ["Wet Market"] * 3 + ["Trolley"] * 4


def sample_outlets(provs: list[dict]) -> list[dict]:
    """Generate 34 outlets whose column totals match the 4 matchup specs."""
    rnd = random.Random(202611)
    types = _TYPES[:]
    rnd.shuffle(types)

    # Exact per-product W / L / T vectors across the 34 outlets:
    # Pair 0 (CB LITE 7:10 GB SNOW): 14 W, 18 L, 2 T
    # Pair 1 (WATER 500 7:10 Vital): 11 W, 21 L, 2 T
    # Pair 2 (EXPREZ Can 10:8 Idol): 19 W, 13 L, 2 T
    # Pair 3 (WURKZ 10:9 Boostrong): 20 W, 12 L, 2 T
    coords = []
    for town_name, lat, lon, n, spread in _TOWNS:
        for _ in range(n):
            sp = spread
            for _try in range(60):
                la = round(lat + rnd.uniform(-sp, sp), 5)
                lo = round(lon + rnd.uniform(-sp, sp), 5)
                if province_of(lo, la, provs) != "Outside Cambodia":
                    break
                sp *= 0.93
            coords.append((town_name, la, lo))

    col_pools = [
        ["W"] * 14 + ["L"] * 18 + ["T"] * 2,
        ["W"] * 11 + ["L"] * 21 + ["T"] * 2,
        ["W"] * 19 + ["L"] * 13 + ["T"] * 2,
        ["W"] * 20 + ["L"] * 12 + ["T"] * 2,
    ]
    # Bias W toward Southern / Central outlets and L toward North-West / Central competitors for realistic clusters
    rows = []
    for i, (town_name, la, lo) in enumerate(coords):
        rows.append({
            "name": f"R1-PTM6 Outlet {i + 1:02d} ({town_name})",
            "type": types[i],
            "lat": la,
            "lon": lo,
            "province": province_of(lo, la, provs),
            "pairs": ["W", "W", "W", "W"],
        })

    # Assign each product column deterministically with regional realism
    for p_idx, pool in enumerate(col_pools):
        order = list(range(len(rows)))
        if p_idx in (0, 1):
            order.sort(key=lambda idx: (rows[idx]["lat"] - rows[idx]["lon"] * 0.35 + rnd.uniform(-0.18, 0.18)), reverse=True)
            n_l = pool.count("L")
            n_w = pool.count("W")
            for rank, r_i in enumerate(order):
                rows[r_i]["pairs"][p_idx] = "L" if rank < n_l else ("W" if rank < n_l + n_w else "T")
        else:
            order.sort(key=lambda idx: (rows[idx]["lon"] - rows[idx]["lat"] * 0.25 + rnd.uniform(-0.18, 0.18)), reverse=True)
            n_w = pool.count("W")
            n_l = pool.count("L")
            for rank, r_i in enumerate(order):
                rows[r_i]["pairs"][p_idx] = "W" if rank < n_w else ("L" if rank < n_w + n_l else "T")

    return rows


def outlet_result(pairs: list[str]) -> str:
    w, l, t = pairs.count("W"), pairs.count("L"), pairs.count("T")
    if w + l + t == 0:
        return "No data"
    if w > l:
        return "Win"
    if l > w:
        return "Lose"
    return "Tie"


def render_preview(base_path: Path, outlets: list[dict], out_path: Path) -> None:
    """Render high-res example map preview matching the geospatial bubble map aesthetic."""
    img = Image.open(base_path).convert("RGBA")
    ov = Image.new("RGBA", img.size, (0, 0, 0, 0))
    d = ImageDraw.Draw(ov)

    pal = {
        "Win": ((46, 160, 67, 135), (20, 105, 47, 245)),
        "Lose": ((192, 57, 43, 138), (122, 24, 24, 245)),
        "Tie": ((245, 180, 0, 145), (160, 110, 0, 245)),
    }

    # Draw outer concentric cluster rings on major city hubs (like reference image)
    hub_rings = [
        (104.928, 11.556, 56, "Win"),    # Phnom Penh metropolitan cluster
        (103.856, 13.363, 46, "Lose"),   # Siem Reap cluster
        (103.202, 13.096, 44, "Lose"),   # Battambang cluster
        (105.464, 11.993, 44, "Win"),    # Kampong Cham cluster
        (103.530, 10.609, 38, "Win"),    # Sihanoukville cluster
        (104.182, 10.610, 38, "Win"),    # Kampot cluster
    ]
    for lon, lat, rad, kind in hub_rings:
        x, y = to_px(lon, lat)
        fill, edge = pal[kind]
        halo_fill = (fill[0], fill[1], fill[2], 55)
        d.ellipse([x - rad, y - rad, x + rad, y + rad], fill=halo_fill, outline=edge, width=4)

    # Individual outlet bubbles
    for i, o in enumerate(outlets):
        r_kind = outlet_result(o["pairs"])
        if r_kind not in pal:
            continue
        x, y = to_px(o["lon"], o["lat"])
        fill, edge = pal[r_kind]
        w_cnt = o["pairs"].count("W")
        l_cnt = o["pairs"].count("L")
        rad = 22 + max(w_cnt, l_cnt) * 4
        d.ellipse([x - rad, y - rad, x + rad, y + rad], fill=fill, outline=edge, width=4)
        # Inner core ring for high-dominance outlets (3+ wins or 3+ losses)
        if max(w_cnt, l_cnt) >= 3:
            ir = rad - 9
            core_fill = (fill[0], fill[1], fill[2], 195)
            d.ellipse([x - ir, y - ir, x + ir, y + ir], fill=core_fill, outline=edge, width=3)

    # Re-draw city labels with crisp white halo on top of bubbles so city names remain legible
    f_city = _font("times.ttf", 33)
    f_cityb = _font("timesbd.ttf", 42)
    for name, lat, lon, major in CITIES:
        x, y = to_px(lon, lat)
        d.ellipse([x - 5, y - 5, x + 5, y + 5], fill=(28, 34, 42, 255))
        f = f_cityb if major else f_city
        d.text((x + 14, y - 6), name, font=f, fill=(24, 30, 38, 255), anchor="lm",
               stroke_width=5, stroke_fill=(255, 255, 255, 240))
        d.text((x + 14, y - 6), name, font=f, fill=(24, 30, 38, 255), anchor="lm")

    # Callout boxes with dashed leader lines (matching reference geospatial briefing map)
    callouts = [
        # Top-left box pointing to NW Cambodia (Siem Reap / Battambang)
        (36, 36, 740, 215, 103.52, 13.22,
         "North-West Cluster (Siem Reap & Battambang)",
         "Competitor Win Zone: GB SNOW (10 vs 7 CB LITE) &",
         "Vital 500mL (10 vs 7 CAMBODIA WATER) lead in 6/6 outlets."),
        # Bottom-left box pointing to Phnom Penh / Central-South
        (36, 1310, 790, 1495, 104.92, 11.55,
         "Phnom Penh & Southern Corridor (18 Outlets)",
         "CMFB Stronghold: EXPREZ Can (10 : 8 vs Idol Can 330ml)",
         "and WURKZ (10 : 9 vs Boostrong) win 78% of outlets."),
    ]
    for bx0, by0, bx1, by1, tlon, tlat, h1, h2, h3 in callouts:
        tx, ty = to_px(tlon, tlat)
        ax = bx1 if tx > bx1 else (bx0 if tx < bx0 else (bx0 + bx1) / 2)
        ay = by1 if ty > by1 else (by0 if ty < by0 else (by0 + by1) / 2)
        _dashed(d, (ax, ay), (tx, ty), (30, 41, 59, 230), 3, dash=14, gap=9)
        d.ellipse([tx - 6, ty - 6, tx + 6, ty + 6], fill=(30, 41, 59, 255))
        d.rounded_rectangle([bx0, by0, bx1, by1], radius=12, fill=(255, 255, 255, 245), outline=(30, 41, 59, 255), width=3)
        d.text((bx0 + 20, by0 + 34), h1, font=_font("arialbd.ttf", 24), fill=(13, 104, 50, 255), anchor="lm")
        d.text((bx0 + 20, by0 + 86), h2, font=_font("arial.ttf", 22), fill=(30, 41, 59, 255), anchor="lm")
        d.text((bx0 + 20, by0 + 132), h3, font=_font("arial.ttf", 22), fill=(30, 41, 59, 255), anchor="lm")

    Image.alpha_composite(img, ov).convert("RGB").save(out_path, optimize=True)


def render_sheet2_layout_preview(map_png: Path, logo_png: Path, outlets: list[dict], provs: list[dict], out_path: Path) -> None:
    """Render a full 2400x1860 visual preview of Excel Sheet 2 ('Own Win-Lose Map')."""
    W, H = 2400, 1860
    canvas = Image.new("RGB", (W, H), (255, 255, 255))
    d = ImageDraw.Draw(canvas)

    # Top Header Banner
    d.rectangle([0, 0, W, 118], fill=(13, 104, 50))
    d.rounded_rectangle([18, 12, 248, 106], radius=14, fill=(255, 255, 255))
    if logo_png.exists():
        lg = Image.open(logo_png).convert("RGBA")
        lh = 76
        lw = int(lh * lg.width / lg.height)
        lg = lg.resize((lw, lh), Image.Resampling.LANCZOS)
        canvas.paste(lg, (18 + (230 - lw) // 2, 21), lg)

    d.text((275, 42), "Sheet 2 — Own Product Win / Lose Map: R1-PTM6  |  CB LITE · CAMBODIA WATER 500ml · EXPREZ Can · WURKZ",
           font=_font("arialbd.ttf", 31), fill=(255, 255, 255), anchor="lm")
    d.text((275, 84), "Own = CB LITE · CAMBODIA WATER 500ml · EXPREZ Can · WURKZ     |     Win = own movement beats strongest competitor     |     34 Outlets Mapped",
           font=_font("arial.ttf", 21), fill=(209, 250, 229), anchor="lm")

    # 5 KPI Cards
    res = [outlet_result(o["pairs"]) for o in outlets]
    n_win, n_lose, n_tie = res.count("Win"), res.count("Lose"), res.count("Tie")
    mapped = n_win + n_lose + n_tie
    win_rate = round(n_win * 100 / mapped) if mapped else 0
    kpis = [
        ("OUTLETS MAPPED", str(mapped), (23, 57, 75), "with GPS + product data"),
        ("WIN OUTLETS", str(n_win), (11, 128, 67), "own products lead"),
        ("LOSE OUTLETS", str(n_lose), (198, 40, 40), "competitor leads"),
        ("TIE OUTLETS", str(n_tie), (183, 121, 31), "equal movement"),
        ("WIN RATE", f"{win_rate}%", (23, 57, 75), "win / mapped outlets"),
    ]
    for i, (lbl, val, clr, sub) in enumerate(kpis):
        kx = 24 + i * 472
        ky, kw, kh = 136, 456, 126
        d.rounded_rectangle([kx, ky, kx + kw, ky + kh], radius=14, fill=(247, 251, 249), outline=(13, 104, 50), width=2)
        d.text((kx + kw / 2, ky + 24), lbl, font=_font("arialbd.ttf", 17), fill=(100, 116, 139), anchor="mm")
        d.text((kx + kw / 2, ky + 68), val, font=_font("arialbd.ttf", 42), fill=clr, anchor="mm")
        d.text((kx + kw / 2, ky + 104), sub, font=_font("arial.ttf", 16), fill=(100, 116, 139), anchor="mm")

    # Left: Cambodia Map
    m_im = Image.open(map_png).convert("RGB").resize((1460, 1255), Image.Resampling.LANCZOS)
    canvas.paste(m_im, (24, 280))
    d.rectangle([24, 280, 24 + 1460, 280 + 1255], outline=(148, 163, 184), width=2)

    # Right Table 1: Win / Lose by Product
    rx, rw = 1506, 870
    d.rounded_rectangle([rx, 280, rx + rw, 320], radius=8, fill=(13, 104, 50))
    d.text((rx + 16, 300), "Win / Lose by Product (4 Head-to-Head Matchups)", font=_font("arialbd.ttf", 20), fill=(255, 255, 255), anchor="lm")
    d.rectangle([rx, 322, rx + rw, 356], fill=(226, 232, 240))
    d.text((rx + 14, 339), "Own Product vs Competitor (Movement)", font=_font("arialbd.ttf", 16), fill=(30, 41, 59), anchor="lm")
    for idx, h in enumerate(["Win", "Lose", "Tie", "Win Rate"]):
        d.text((rx + 545 + idx * 88, 339), h, font=_font("arialbd.ttf", 16), fill=(30, 41, 59), anchor="mm")

    tot_w = tot_l = tot_t = 0
    for i, m in enumerate(MATCHUP_SPECS):
        ry = 358 + i * 42
        vals = [o["pairs"][i] for o in outlets]
        w, l, t = vals.count("W"), vals.count("L"), vals.count("T")
        tot_w += w; tot_l += l; tot_t += t
        pct = round(w * 100 / (w + l + t)) if (w + l + t) else 0
        d.rectangle([rx, ry, rx + rw, ry + 42], fill=(255, 255, 255) if i % 2 == 0 else (248, 250, 252), outline=(241, 245, 249))
        d.text((rx + 14, ry + 21), f"{m['own']} vs {m['comp']} ({m['own_move']} : {m['comp_move']})", font=_font("arialbd.ttf", 16), fill=(13, 104, 50), anchor="lm")
        d.text((rx + 545, ry + 21), str(w), font=_font("arialbd.ttf", 17), fill=(11, 128, 67), anchor="mm")
        d.text((rx + 633, ry + 21), str(l), font=_font("arialbd.ttf", 17), fill=(198, 40, 40), anchor="mm")
        d.text((rx + 721, ry + 21), str(t), font=_font("arialbd.ttf", 17), fill=(183, 121, 31), anchor="mm")
        # Win rate bar
        bx, by_bar, bw_bar, bh_bar = rx + 768, ry + 10, 86, 22
        d.rectangle([bx, by_bar, bx + bw_bar, by_bar + bh_bar], fill=(241, 245, 249))
        d.rectangle([bx, by_bar, bx + int(bw_bar * pct / 100), by_bar + bh_bar], fill=(92, 184, 116))
        d.text((bx + bw_bar / 2, ry + 21), f"{pct}%", font=_font("arialbd.ttf", 15), fill=(15, 23, 42), anchor="mm")

    ry_tot = 358 + 4 * 42
    tot_pct = round(tot_w * 100 / (tot_w + tot_l + tot_t))
    d.rectangle([rx, ry_tot, rx + rw, ry_tot + 40], fill=(233, 245, 238), outline=(183, 223, 200))
    d.text((rx + 14, ry_tot + 20), "All own products (Total across 4 matchups)", font=_font("arialbd.ttf", 16), fill=(13, 104, 50), anchor="lm")
    d.text((rx + 545, ry_tot + 20), str(tot_w), font=_font("arialbd.ttf", 17), fill=(11, 128, 67), anchor="mm")
    d.text((rx + 633, ry_tot + 20), str(tot_l), font=_font("arialbd.ttf", 17), fill=(198, 40, 40), anchor="mm")
    d.text((rx + 721, ry_tot + 20), str(tot_t), font=_font("arialbd.ttf", 17), fill=(183, 121, 31), anchor="mm")
    d.text((rx + 811, ry_tot + 20), f"{tot_pct}%", font=_font("arialbd.ttf", 17), fill=(13, 104, 50), anchor="mm")

    # Right Table 2: Win / Lose by Province
    py = 582
    d.rounded_rectangle([rx, py, rx + rw, py + 40], radius=8, fill=(13, 104, 50))
    d.text((rx + 16, py + 20), "Win / Lose by Province (Cambodia ADM1)", font=_font("arialbd.ttf", 20), fill=(255, 255, 255), anchor="lm")
    d.rectangle([rx, py + 42, rx + rw, py + 74], fill=(226, 232, 240))
    d.text((rx + 14, py + 58), "Province", font=_font("arialbd.ttf", 16), fill=(30, 41, 59), anchor="lm")
    for idx, h in enumerate(["Win", "Lose", "Tie", "Outlets", "Win Rate"]):
        d.text((rx + 455 + idx * 88, py + 58), h, font=_font("arialbd.ttf", 16), fill=(30, 41, 59), anchor="mm")

    p_rows = []
    for p in provs:
        cnt = {k: sum(1 for o, rr in zip(outlets, res) if o["province"] == p["name"] and rr == k) for k in ("Win", "Lose", "Tie")}
        p_rows.append((p["name"], cnt["Win"], cnt["Lose"], cnt["Tie"], sum(cnt.values())))
    p_rows.sort(key=lambda x: (-x[4], x[0]))

    for i, (pname, w, l, t, tot_p) in enumerate(p_rows[:22]):
        ry = py + 76 + i * 39
        pct = round(w * 100 / tot_p) if tot_p else 0
        d.rectangle([rx, ry, rx + rw, ry + 39], fill=(255, 255, 255) if i % 2 == 0 else (248, 250, 252), outline=(241, 245, 249))
        fg = (15, 23, 42) if tot_p else (148, 163, 184)
        d.text((rx + 14, ry + 19), pname, font=_font("arialbd.ttf" if tot_p else "arial.ttf", 15), fill=fg, anchor="lm")
        d.text((rx + 455, ry + 19), str(w), font=_font("arialbd.ttf", 15), fill=(11, 128, 67) if w else fg, anchor="mm")
        d.text((rx + 543, ry + 19), str(l), font=_font("arialbd.ttf", 15), fill=(198, 40, 40) if l else fg, anchor="mm")
        d.text((rx + 631, ry + 19), str(t), font=_font("arialbd.ttf", 15), fill=(183, 121, 31) if t else fg, anchor="mm")
        d.text((rx + 719, ry + 19), str(tot_p), font=_font("arialbd.ttf", 15), fill=fg, anchor="mm")
        bx, by_bar, bw_bar, bh_bar = rx + 768, ry + 9, 86, 20
        d.rectangle([bx, by_bar, bx + bw_bar, by_bar + bh_bar], fill=(241, 245, 249))
        if pct > 0:
            d.rectangle([bx, by_bar, bx + int(bw_bar * pct / 100), by_bar + bh_bar], fill=(92, 184, 116))
        d.text((bx + bw_bar / 2, ry + 19), f"{pct}%", font=_font("arialbd.ttf", 14), fill=fg, anchor="mm")

    # Bottom Outlet Detail Table Sample
    by = 1555
    d.rounded_rectangle([24, by, 2376, by + 38], radius=8, fill=(13, 104, 50))
    d.text((40, by + 19), "Outlet Win / Lose Detail (Rows 58..91 in Excel Sheet 2 — Dynamic Formulas Drive Map & KPIs)",
           font=_font("arialbd.ttf", 19), fill=(255, 255, 255), anchor="lm")

    for i, o in enumerate(outlets[:12]):
        col = i // 6
        row = i % 6
        ox = 36 + col * 1170
        oy = by + 54 + row * 38
        r_str = res[i]
        d.rounded_rectangle([ox, oy, ox + 1150, oy + 33], radius=6, fill=(248, 250, 252) if row % 2 else (255, 255, 255), outline=(226, 232, 240))
        d.text((ox + 12, oy + 16), f"#{i+1:02d}  {o['name']}  •  {o['type']}  •  {o['province']} ({o['lat']:.4f}, {o['lon']:.4f})",
               font=_font("arial.ttf", 14), fill=(30, 41, 59), anchor="lm")
        d.text((ox + 640, oy + 16), f"CB LITE:{o['pairs'][0]}  |  WATER:{o['pairs'][1]}  |  EXPREZ Can:{o['pairs'][2]}  |  WURKZ:{o['pairs'][3]}",
               font=_font("arialbd.ttf", 14), fill=(51, 65, 85), anchor="lm")
        bg_c = (214, 240, 222) if r_str == "Win" else ((249, 217, 217) if r_str == "Lose" else (253, 240, 200))
        fg_c = (11, 128, 67) if r_str == "Win" else ((198, 40, 40) if r_str == "Lose" else (183, 121, 31))
        d.rounded_rectangle([ox + 1068, oy + 5, ox + 1140, oy + 28], radius=6, fill=bg_c)
        d.text((ox + 1104, oy + 16), r_str.upper(), font=_font("arialbd.ttf", 14), fill=fg_c, anchor="mm")

    canvas.save(out_path, optimize=True)


