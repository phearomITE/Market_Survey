"""Extract topology-preserving, gap-free Commune, Dealer, and Province boundaries from Map_KML.kml.

Uses shared-arc (TopoJSON-style) simplification so adjacent communes share the EXACT same
vertices and edges (zero white slivers, zero gaps, zero overlaps), and dissolves the 65 Dealer
and 25 Province outer boundaries directly from those exact same simplified commune rings.
"""
from __future__ import annotations

import json
import re
import sys
import xml.etree.ElementTree as ET
from collections import defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
import winlose_geo as g  # noqa: E402

KML_PATH = Path(r"d:\Bot\Banner_Tracking_Data_Warehouse\reference\Map_KML.kml")
OUT_TERRITORIES = ROOT / "app" / "web" / "kml_territories.json"
OUT_COMMUNES = ROOT / "app" / "web" / "kml_communes.json"

SCALE = 10000  # 0.0001 deg (~11m precision) for crisp, clean GIS boundaries
SIMPLIFY_TOL = 0.00075  # ~80m shared-arc tolerance (smooth, zero jagged steps)

PRO_NAMES = {
    "1": "Banteay Meanchey", "2": "Battambang", "3": "Kampong Cham", "4": "Kampong Chhnang",
    "5": "Kampong Speu", "6": "Kampong Thom", "7": "Kampot", "8": "Kandal", "9": "Koh Kong",
    "10": "Kratie", "11": "Mondulkiri", "12": "Phnom Penh", "13": "Preah Vihear",
    "14": "Prey Veng", "15": "Pursat", "16": "Ratanakiri", "17": "Siem Reap",
    "18": "Preah Sihanouk", "19": "Stung Treng", "20": "Svay Rieng", "21": "Takeo",
    "22": "Oddar Meanchey", "23": "Kep", "24": "Pailin", "25": "Tboung Khmum",
}

DEALERS_BY_REGION = {
    "R1": ["CA1", "CA2", "CA3", "CA4", "CA5", "CA6", "CA7", "CA8", "CA9", "PTM6"],
    "R2": ["BTI6", "CPH2", "KDL1", "KHT3", "KRV5", "KSV5", "KTB1", "PKB4", "PMR5", "SVA7", "SVR4", "TAK2"],
    "R3": ["CUK7", "KKG3", "KPS7", "KPT2", "KSM1", "KSP3", "KTR4", "PNP6", "SRA5", "TPG2"],
    "R4": ["BTB1", "BVL6", "KCG4", "KTL6", "MRS5", "PLN4", "PUS5", "VVG1"],
    "R5": ["BMC2", "CHK6", "KRG7", "KTH2", "KTM8", "PPR8", "PPT3", "PUK7", "SRP1"],
    "R6": ["BTY8", "KCM1", "MMT3", "STT4", "TKM2"],
    "R7": ["BKE7", "KRT1", "KSA5", "MDK2", "RTK4", "SNL6", "STR3"],
    "R8": ["AVG4", "CKS1", "PVH3", "SMR5"],
}
REGION_OF_DEALER = {d: r for r, ds in DEALERS_BY_REGION.items() for d in ds}

Point = tuple[float, float]
QPoint = tuple[int, int]


def parse_ring(text: str) -> list[Point]:
    pts: list[Point] = []
    for tok in (text or "").strip().split():
        parts = tok.split(",")
        if len(parts) >= 2:
            pt = (round(float(parts[0]), 5), round(float(parts[1]), 5))
            if not pts or pts[-1] != pt:
                pts.append(pt)
    if len(pts) >= 3 and pts[0] != pts[-1]:
        pts.append(pts[0])
    return pts


def extract_district(deal_str: str) -> str:
    m = re.search(r"\[([^\]]+)\]", deal_str or "")
    return m.group(1).strip() if m else ""


def extract_commune_kh(deal_str: str) -> str:
    s = (deal_str or "").strip()
    if "[" in s:
        s = s.split("[", 1)[0].strip()
    return s


def simplify_rings_topology_preserving(
    rings: list[list[Point]],
    tol: float = SIMPLIFY_TOL,
    scale: int = SCALE,
) -> list[list[QPoint]]:
    """TopoJSON-style shared-arc simplification.

    Every shared boundary between two adjacent polygons is simplified ONCE,
    guaranteeing identical quantized vertices on both sides (zero gaps / slivers).
    """
    neighbors: dict[Point, set[Point]] = defaultdict(set)
    for ring in rings:
        n = len(ring) - 1
        for i in range(n):
            a, b = ring[i], ring[i + 1]
            if a != b:
                neighbors[a].add(b)
                neighbors[b].add(a)

    junctions = {p for p, nb in neighbors.items() if len(nb) != 2}
    arc_cache: dict[tuple[Point, ...], list[QPoint]] = {}

    def simplify_arc(arc: list[Point]) -> list[QPoint]:
        if len(arc) <= 2:
            return [(round(x * scale), round(y * scale)) for x, y in arc]
        fwd = tuple(arc)
        rev = tuple(reversed(arc))
        if fwd <= rev:
            key = fwd
            is_rev = False
        else:
            key = rev
            is_rev = True

        cached = arc_cache.get(key)
        if cached is None:
            simp = g.dp_simplify([[x, y] for x, y in key], tol)
            qpts: list[QPoint] = []
            for x, y in simp:
                qp = (round(x * scale), round(y * scale))
                if not qpts or qpts[-1] != qp:
                    qpts.append(qp)
            # Always guarantee endpoints are preserved even after quantization
            start_q = (round(key[0][0] * scale), round(key[0][1] * scale))
            end_q = (round(key[-1][0] * scale), round(key[-1][1] * scale))
            if not qpts:
                qpts = [start_q, end_q]
            else:
                qpts[0] = start_q
                qpts[-1] = end_q
            arc_cache[key] = qpts
            cached = qpts

        return list(reversed(cached)) if is_rev else list(cached)

    out_rings: list[list[QPoint]] = []
    for ring in rings:
        pts = ring[:-1]  # open ring without duplicate closing point
        n = len(pts)
        if n < 3:
            out_rings.append([])
            continue

        j_idxs = [i for i, p in enumerate(pts) if p in junctions]
        if not j_idxs:
            # Isolated polygon with no shared junctions: split at leftmost & rightmost vertices
            i_min = min(range(n), key=lambda i: pts[i])
            i_max = max(range(n), key=lambda i: pts[i])
            if i_min == i_max:
                j_idxs = [0]
            else:
                j_idxs = sorted([i_min, i_max])

        rebuilt: list[QPoint] = []
        m = len(j_idxs)
        for k in range(m):
            start_i = j_idxs[k]
            end_i = j_idxs[(k + 1) % m]
            if start_i < end_i:
                arc = pts[start_i : end_i + 1]
            else:
                arc = pts[start_i:] + pts[: end_i + 1]
            s_arc = simplify_arc(arc)
            if rebuilt:
                s_arc = s_arc[1:]  # avoid duplicating junction vertex
            rebuilt.extend(s_arc)

        # Deduplicate consecutive identical points and close ring
        clean: list[QPoint] = []
        for qp in rebuilt:
            if not clean or clean[-1] != qp:
                clean.append(qp)
        if len(clean) >= 2 and clean[0] == clean[-1]:
            clean.pop()
        if len(clean) >= 3:
            clean.append(clean[0])
            out_rings.append(clean)
        else:
            out_rings.append([])

    return out_rings


def dissolve_qrings(rings: list[list[QPoint]]) -> list[list[QPoint]]:
    """Cancel shared internal directed edges (a->b vs b->a) to get exact clean outer boundaries."""
    edges: dict[tuple[QPoint, QPoint], int] = defaultdict(int)
    for ring in rings:
        for i in range(len(ring) - 1):
            a, b = ring[i], ring[i + 1]
            if a == b:
                continue
            if edges[(b, a)] > 0:
                edges[(b, a)] -= 1
                if edges[(b, a)] == 0:
                    del edges[(b, a)]
            else:
                edges[(a, b)] += 1

    adj: dict[QPoint, list[QPoint]] = defaultdict(list)
    for (a, b), cnt in edges.items():
        for _ in range(cnt):
            adj[a].append(b)

    out: list[list[QPoint]] = []
    while adj:
        start = next(iter(adj))
        path = [start]
        cur = start
        while adj[cur]:
            nxt = adj[cur].pop()
            if not adj[cur]:
                del adj[cur]
            path.append(nxt)
            cur = nxt
            if cur == start:
                break
        if len(path) >= 4:
            out.append(path)
    return out


def flatten_qring(ring: list[QPoint]) -> list[int]:
    flat: list[int] = []
    for x, y in ring:
        flat.append(x)
        flat.append(y)
    return flat


def main() -> None:
    tree = ET.parse(KML_PATH)
    root = tree.getroot()
    ns = {"k": "http://www.opengis.net/kml/2.2"}

    # 1. Collect every commune ring with metadata
    raw_items: list[dict] = []
    raw_rings: list[list[Point]] = []

    for pm in root.findall(".//k:Placemark", ns):
        sd = {x.attrib.get("name"): (x.text or "").strip() for x in pm.findall(".//k:SimpleData", ns)}
        dlr = sd.get("0001- DEALER 20241022_DEALER") or sd.get("Masterlist outlet R1-R6-Roith_DEALER CODE") or ""
        pcode = sd.get("PRO_CODE", "")
        pname = PRO_NAMES.get(pcode, f"P{pcode}")
        cname = sd.get("HRName") or sd.get("COM_CODE") or ""
        deal_str = sd.get("0001- DEAL", "")
        dist = extract_district(deal_str)
        cname_kh = extract_commune_kh(deal_str) or cname

        for ob in pm.findall(".//k:outerBoundaryIs//k:coordinates", ns):
            ring = parse_ring(ob.text or "")
            if len(ring) >= 4:
                raw_items.append({
                    "dealer": dlr,
                    "province": pname,
                    "commune": cname,
                    "commune_kh": cname_kh,
                    "district": dist,
                })
                raw_rings.append(ring)

    # 2. Topology-preserving shared-arc simplification across ALL communes simultaneously!
    simp_rings = simplify_rings_topology_preserving(raw_rings, tol=SIMPLIFY_TOL, scale=SCALE)

    # 3. Group simplified rings by dealer & province (exact same vertices!)
    by_dealer_rings: dict[str, list[list[QPoint]]] = defaultdict(list)
    by_prov_rings: dict[str, list[list[QPoint]]] = defaultdict(list)
    dealer_provs: dict[str, set[str]] = defaultdict(set)
    communes_by_dealer: dict[str, list[list]] = defaultdict(list)

    for item, qring in zip(raw_items, simp_rings):
        if len(qring) < 4:
            continue
        dlr = item["dealer"]
        pname = item["province"]
        by_prov_rings[pname].append(qring)
        if dlr:
            dealer_provs[dlr].add(pname)
            by_dealer_rings[dlr].append(qring)
            communes_by_dealer[dlr].append([
                item["commune"],
                item["district"],
                flatten_qring(qring),
                pname,
                item["commune_kh"],
            ])

    # 4. Dissolve Dealer & Province outer boundaries from the EXACT SAME simplified commune rings
    dealers_out = []
    for dlr in sorted(by_dealer_rings):
        drings = dissolve_qrings(by_dealer_rings[dlr])
        packed = [flatten_qring(r) for r in drings if len(r) >= 4]
        if not packed:
            continue
        dealers_out.append([
            dlr,
            REGION_OF_DEALER.get(dlr, "R1"),
            sorted(dealer_provs[dlr]),
            packed,
        ])

    provs_out = []
    for pname in sorted(by_prov_rings):
        prings = dissolve_qrings(by_prov_rings[pname])
        packed = [flatten_qring(r) for r in prings if len(r) >= 4]
        if not packed:
            continue
        provs_out.append([pname, packed])

    terr_payload = {
        "scale": SCALE,
        "source": "Map_KML.kml",
        "dealers": dealers_out,
        "provinces": provs_out,
    }
    OUT_TERRITORIES.write_text(json.dumps(terr_payload, separators=(",", ":"), ensure_ascii=False), encoding="utf-8")

    comm_payload = {"_scale": SCALE}
    for dlr in sorted(communes_by_dealer):
        comm_payload[dlr] = communes_by_dealer[dlr]
    OUT_COMMUNES.write_text(json.dumps(comm_payload, separators=(",", ":"), ensure_ascii=False), encoding="utf-8")

    print(
        f"Wrote {OUT_TERRITORIES.name}: {OUT_TERRITORIES.stat().st_size:,} bytes "
        f"({len(dealers_out)} dealers, {len(provs_out)} provinces)"
    )
    print(
        f"Wrote {OUT_COMMUNES.name}: {OUT_COMMUNES.stat().st_size:,} bytes "
        f"({sum(len(v) for v in communes_by_dealer.values())} communes across {len(communes_by_dealer)} dealers)"
    )


if __name__ == "__main__":
    main()
