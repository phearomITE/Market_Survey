from __future__ import annotations

import io
import re
from typing import Any, Dict, List, Optional

import openpyxl

from ..config import REPO_DIR
from .catalog import (
    CMFB_OWN_PRODUCTS,
    DEFAULT_COMPARISON_OWN,
    LEFT_TABLE_LAYOUT,
    RIGHT_TABLE_LAYOUT,
    resolve_weekly_dont_block,
)
from .seed_service import load_base_survey_json

TEMPLATE_XLSX = REPO_DIR / "templates" / "template_general.xlsx"


def clean_note_sentence(line: str, idx: int) -> str:
    s = re.sub(r"\s+", " ", str(line or "")).strip()
    s = re.sub(r"^(\d+\s*[.)\-]\s*)+", "", s).strip()
    if not s or s == "—" or s.startswith("— No "):
        return s or "—"
    return f"{idx + 1}. {s}"


def _build_comparisons(all_skus: List[Dict[str, Any]], own_list: List[str]) -> List[Dict[str, Any]]:
    def find_sku(label: str) -> Dict[str, Any]:
        low = label.lower()
        for r in all_skus:
            rl = str(r.get("label", "")).lower()
            if rl == low or (low == "ize cola pet 1.5l" and rl == "ize cola pet 1.5l all skus"):
                return r
        return {"label": label, "move": None, "avail": 0}

    out: List[Dict[str, Any]] = []
    for own_name in own_list:
        prod = next((p for p in CMFB_OWN_PRODUCTS if str(p["cmfb"]).lower() == own_name.lower()), None)
        own_r = find_sku(own_name)
        cands = list(prod["comps"]) if prod else ["GB SNOW"]
        best = {"label": cands[0], "move": None, "avail": 0}
        for cn in cands:
            cr = find_sku(str(cn))
            cm = cr.get("move")
            bm = best.get("move")
            if cm is not None and (bm is None or cm > bm or (cm == bm and cr.get("avail", 0) > best.get("avail", 0))):
                best = cr
        out.append({
            "own": own_name,
            "ownMove": own_r.get("move"),
            "comp": best.get("label"),
            "compMove": best.get("move"),
            "win": int(best.get("avail") or 0),
        })
    return out


def build_dealer_report(region_dealer: str = "ALL", override: Optional[Dict[str, Any]] = None) -> Dict[str, Any]:
    base = load_base_survey_json()
    reports = base.get("reports", {})
    rec = reports.get(region_dealer) or reports.get("ALL") or {}
    override = override or {}

    total_outlets = int(rec.get("tot", 0))
    report_date = str(rec.get("dt", "2026-11-28"))
    location = override.get("location") or str(rec.get("loc", "All Cambodia"))
    move_overrides: Dict[str, Optional[int]] = override.get("move_overrides") or {}

    sku_map: Dict[str, List[Any]] = rec.get("c") or {}
    b_arr = rec.get("b") or [0, 0, 0, 0]
    outlet_types = {
        "Wholesale": int(b_arr[0]) if len(b_arr) > 0 else 0,
        "Drink Shop": int(b_arr[1]) if len(b_arr) > 1 else 0,
        "Wet Market": int(b_arr[2]) if len(b_arr) > 2 else 0,
        "Trolley": int(b_arr[3]) if len(b_arr) > 3 else 0,
    }

    def build_table_rows(layout: List[tuple[str, List[tuple[str, str]]]]) -> List[Dict[str, Any]]:
        out: List[Dict[str, Any]] = []
        for sec_title, skus in layout:
            out.append({"type": "section", "title": sec_title})
            for lbl, ownership in skus:
                vals = sku_map.get(lbl) or [0, 0, 0, 0, None, "—", "—"]
                c1 = int(vals[0] or 0)
                c2 = int(vals[1] or 0)
                c3 = int(vals[2] or 0)
                c4 = int(vals[3] or 0)
                avail = c1 + c2 + c3 + c4
                pct = (avail / total_outlets) if total_outlets > 0 else 0.0
                base_move = vals[4] if len(vals) > 4 else None
                move_val = move_overrides[lbl] if lbl in move_overrides else base_move
                bbe = str(vals[5] or "—") if len(vals) > 5 else "—"
                ncp = vals[6] if len(vals) > 6 and vals[6] not in (None, "") else "—"
                out.append({
                    "type": "sku",
                    "label": lbl,
                    "ownership": ownership,
                    "bbe": bbe,
                    "c1": c1,
                    "c2": c2,
                    "c3": c3,
                    "c4": c4,
                    "avail": avail,
                    "pct": pct,
                    "move": move_val,
                    "ncp": ncp,
                })
        return out

    left_rows = build_table_rows(LEFT_TABLE_LAYOUT)
    right_rows = build_table_rows(RIGHT_TABLE_LAYOUT)
    all_skus = [r for r in (left_rows + right_rows) if r.get("type") == "sku"]

    own_list = override.get("comparison_own_products") or DEFAULT_COMPARISON_OWN
    comparisons = _build_comparisons(all_skus, own_list)

    raw_iss = override.get("issues") if isinstance(override.get("issues"), list) else (rec.get("iss") or [])
    raw_sug = override.get("suggestions") if isinstance(override.get("suggestions"), list) else (rec.get("sug") or [])
    issues = [clean_note_sentence(l, i) for i, l in enumerate([x for x in raw_iss if x])] or ["—"]
    suggestions = [clean_note_sentence(l, i) for i, l in enumerate([x for x in raw_sug if x])] or ["—"]

    weekly = resolve_weekly_dont_block(report_date)

    return {
        "regionDealer": region_dealer,
        "reportDate": report_date,
        "reportType": "GT",
        "group": rec.get("grp", 2),
        "members": rec.get("mem", 6),
        "location": location,
        "totalOutlets": total_outlets,
        "outletTypes": outlet_types,
        "leftRows": left_rows,
        "rightRows": right_rows,
        "comparisons": comparisons,
        "dontTitle": weekly["dontTitle"],
        "dontRules": weekly["dontRules"],
        "issues": issues,
        "suggestions": suggestions,
    }


def compute_compliance_statuses(overrides_by_dealer: Dict[str, Dict[str, Any]]) -> Dict[str, Any]:
    base = load_base_survey_json()
    reports = base.get("reports", {})
    rows: List[Dict[str, Any]] = []
    for rd, rec in sorted(reports.items()):
        if rd == "ALL":
            continue
        region, dealer = rd.split("-", 1) if "-" in rd else ("R1", rd)
        ov = overrides_by_dealer.get(rd, {})
        iss_raw = ov.get("issues") if isinstance(ov.get("issues"), list) else (rec.get("iss") or [])
        sug_raw = ov.get("suggestions") if isinstance(ov.get("suggestions"), list) else (rec.get("sug") or [])
        iss = [x for x in iss_raw if x and x != "—" and not str(x).startswith("— No ")]
        sug = [x for x in sug_raw if x and x != "—" and not str(x).startswith("— No ")]
        has_iss = len(iss) > 0
        has_sug = len(sug) > 0
        status = "COMPLETED" if (has_iss and has_sug) else ("PARTIAL" if (has_iss or has_sug) else "MISSING")
        rows.append({
            "regionDealer": rd,
            "region": region,
            "dealer": dealer,
            "date": str(rec.get("dt", "2026-11-28")),
            "outlets": int(rec.get("tot", 0)),
            "issuesCount": len(iss),
            "suggestionsCount": len(sug),
            "hasIssues": has_iss,
            "hasSuggestions": has_sug,
            "status": status,
        })
    total = len(rows)
    completed = sum(1 for r in rows if r["status"] == "COMPLETED")
    partial = sum(1 for r in rows if r["status"] == "PARTIAL")
    missing = sum(1 for r in rows if r["status"] == "MISSING")
    return {
        "kpi": {
            "total": total,
            "completed": completed,
            "partial": partial,
            "missing": missing,
            "completionRate": round((completed / total) * 100) if total else 0,
        },
        "items": rows,
    }


def generate_excel_report_bytes(report: Dict[str, Any]) -> bytes:
    """Generate an executive .xlsx report (uses templates/template_general.xlsx in memory; NEVER overwrites it)."""
    wb = openpyxl.load_workbook(TEMPLATE_XLSX) if TEMPLATE_XLSX.exists() else openpyxl.Workbook()
    ws = wb.active
    ws.title = "Market Improvement Report"

    # Write clean summary sheet if template is empty or append a clean data sheet
    data_ws = wb.create_sheet("Summary Data") if TEMPLATE_XLSX.exists() else ws
    data_ws.append(["CMFB Market Improvement Report", report["regionDealer"], report["location"], report["reportDate"]])
    data_ws.append(["Total Outlets", report["totalOutlets"], "Report Type", report["reportType"]])
    data_ws.append([])
    data_ws.append(["Product", "Ownership", "BBE", "WS", "Drink", "Wet", "Trol.", "Avail", "Availability %", "Move /10", "NCP"])
    for row in report["leftRows"] + report["rightRows"]:
        if row.get("type") == "sku":
            data_ws.append([
                row["label"], row["ownership"], row["bbe"],
                row["c1"], row["c2"], row["c3"], row["c4"],
                row["avail"], f"{round(row['pct'] * 100)}%",
                row["move"] if row["move"] is not None else "—",
                row["ncp"],
            ])
    data_ws.append([])
    data_ws.append([report["dontTitle"]])
    for r in report["dontRules"]:
        data_ws.append([r])
    data_ws.append([])
    data_ws.append(["បញ្ហាទីផ្សារ"])
    for r in report["issues"]:
        data_ws.append([r])
    data_ws.append([])
    data_ws.append(["បញ្ហាត្រូវដោះស្រាយ"])
    for r in report["suggestions"]:
        data_ws.append([r])

    buf = io.BytesIO()
    wb.save(buf)
    return buf.getvalue()
