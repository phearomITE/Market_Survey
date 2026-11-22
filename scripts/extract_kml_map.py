"""Extract dissolved 65 Dealer Territories and 25 Provinces from Map_KML.kml into app/web/kml_territories.json."""
from __future__ import annotations

import json
import sys
import xml.etree.ElementTree as ET
from collections import defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
import winlose_geo as g  # noqa: E402

KML_PATH = Path(r"d:\Bot\Banner_Tracking_Data_Warehouse\reference\Map_KML.kml")
OUT_JSON = ROOT / "app" / "web" / "kml_territories.json"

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
    "R3": ["CUK7", "KCG4", "KKG3", "TPG2", "KPS7", "KPT2", "KSM1", "KSP3", "KTL6", "KTR4", "PNP6", "SRA5"],
    "R4": ["BTB1", "BVL6", "KRG7", "MRS5", "PLN4", "PPT3", "PUS5", "VVG1"],
    "R5": ["BMC2", "CHK6", "KTH2", "KTM8", "PPR8", "PUK7", "SRP1"],
    "R6": ["BTY8", "KCM1", "MMT3", "STT4", "TKM2"],
    "R7": ["BKE7", "KRT1", "KSA5", "MDK2", "RTK4", "SNL6", "STR3"],
    "R8": ["AVG4", "CKS1", "PVH3", "SMR5"],
}
REGION_OF_DEALER = {d: r for r, ds in DEALERS_BY_REGION.items() for d in ds}


def parse_ring(text: str) -> list[tuple[float, float]]:
    pts = []
    for tok in (text or "").strip().split():
        parts = tok.split(",")
        if len(parts) >= 2:
            pts.append((round(float(parts[0]), 5), round(float(parts[1]), 5)))
    return pts


def dissolve(rings: list[list[tuple[float, float]]]) -> list[list[tuple[float, float]]]:
    edges: dict[tuple[tuple[float, float], tuple[float, float]], int] = defaultdict(int)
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
    adj: dict[tuple[float, float], list[tuple[float, float]]] = defaultdict(list)
    for (a, b), cnt in edges.items():
        for _ in range(cnt):
            adj[a].append(b)
    out = []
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


def pack_rings(rings: list[list[tuple[float, float]]], tol: float = 0.008) -> list[list[int]]:
    packed = []
    for r in rings:
        simp = g.dp_simplify([[x, y] for x, y in r], tol)
        if len(simp) < 4:
            continue
        flat = []
        for x, y in simp:
            flat.append(round(x * 1000))
            flat.append(round(y * 1000))
        packed.append(flat)
    return packed


def main() -> None:
    tree = ET.parse(KML_PATH)
    root = tree.getroot()
    ns = {"k": "http://www.opengis.net/kml/2.2"}

    by_dealer: dict[str, list] = defaultdict(list)
    by_prov: dict[str, list] = defaultdict(list)
    dealer_provs: dict[str, set[str]] = defaultdict(set)

    for pm in root.findall(".//k:Placemark", ns):
        sd = {x.attrib.get("name"): (x.text or "").strip() for x in pm.findall(".//k:SimpleData", ns)}
        dlr = sd.get("0001- DEALER 20241022_DEALER") or sd.get("Masterlist outlet R1-R6-Roith_DEALER CODE") or ""
        pcode = sd.get("PRO_CODE", "")
        pname = PRO_NAMES.get(pcode, f"P{pcode}")
        if dlr:
            dealer_provs[dlr].add(pname)
        for ob in pm.findall(".//k:outerBoundaryIs//k:coordinates", ns):
            ring = parse_ring(ob.text or "")
            if len(ring) >= 4:
                if dlr:
                    by_dealer[dlr].append(ring)
                by_prov[pname].append(ring)

    dealers_out = []
    for dlr in sorted(by_dealer):
        drings = dissolve(by_dealer[dlr])
        packed = pack_rings(drings, tol=0.007)
        if not packed:
            continue
        dealers_out.append([
            dlr,
            REGION_OF_DEALER.get(dlr, "R1"),
            sorted(dealer_provs[dlr]),
            packed,
        ])

    provs_out = []
    for pname in sorted(by_prov):
        prings = dissolve(by_prov[pname])
        packed = pack_rings(prings, tol=0.008)
        if not packed:
            continue
        provs_out.append([pname, packed])

    payload = {
        "scale": 1000,
        "source": "Map_KML.kml",
        "dealers": dealers_out,
        "provinces": provs_out,
    }
    OUT_JSON.write_text(json.dumps(payload, separators=(",", ":"), ensure_ascii=False), encoding="utf-8")
    print(f"Wrote {OUT_JSON}: {OUT_JSON.stat().st_size} bytes ({len(dealers_out)} dealers, {len(provs_out)} provinces)")


if __name__ == "__main__":
    main()
