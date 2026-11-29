from __future__ import annotations

from datetime import datetime, timezone
from typing import Any, Dict, Optional

from fastapi import APIRouter, Query
from fastapi.responses import Response

from ..database import get_db
from ..schemas import ReportOverrideUpdate
from ..services.catalog import CMFB_OWN_PRODUCTS, NCP_STOCK_ITEMS
from ..services.report_service import (
    build_dealer_report,
    compute_compliance_statuses,
    generate_excel_report_bytes,
)
from ..services.seed_service import load_base_survey_json

router = APIRouter(prefix="/api/reports", tags=["reports"])

_MEMORY_OVERRIDES: Dict[str, Dict[str, Any]] = {}


def _try_db():
    try:
        return get_db()
    except RuntimeError:
        return None


async def _get_override(region_dealer: str) -> Dict[str, Any]:
    db = _try_db()
    if db is not None:
        doc = await db.report_overrides.find_one({"region_dealer": region_dealer}, {"_id": 0})
        return doc or {}
    return _MEMORY_OVERRIDES.get(region_dealer, {})


async def _get_all_overrides() -> Dict[str, Dict[str, Any]]:
    db = _try_db()
    if db is not None:
        docs = await db.report_overrides.find({}, {"_id": 0}).to_list(length=500)
        return {d["region_dealer"]: d for d in docs if d.get("region_dealer")}
    return dict(_MEMORY_OVERRIDES)


@router.get("/catalog")
async def get_catalog() -> Dict[str, Any]:
    base = load_base_survey_json()
    return {
        "ownProducts": CMFB_OWN_PRODUCTS,
        "ncpItems": NCP_STOCK_ITEMS,
        "dealers": base.get("dealers", []),
        "meta": base.get("meta", {}),
    }


@router.get("/summary")
async def get_report_summary(
    dealer: str = Query(default="ALL", description="Region-Dealer code, e.g. R1-CA1 or ALL"),
) -> Dict[str, Any]:
    override = await _get_override(dealer)
    return build_dealer_report(region_dealer=dealer, override=override)


@router.put("/overrides/{region_dealer}")
async def upsert_report_override(
    region_dealer: str,
    payload: ReportOverrideUpdate,
) -> Dict[str, Any]:
    existing = await _get_override(region_dealer)
    update_data = {k: v for k, v in payload.model_dump(exclude_unset=True).items()}
    merged = {
        **existing,
        **update_data,
        "region_dealer": region_dealer,
        "updated_at": datetime.now(timezone.utc).isoformat(),
    }
    if payload.move_overrides is not None:
        merged["move_overrides"] = {
            **(existing.get("move_overrides") or {}),
            **payload.move_overrides,
        }

    db = _try_db()
    if db is not None:
        await db.report_overrides.update_one(
            {"region_dealer": region_dealer},
            {"$set": merged},
            upsert=True,
        )
    else:
        _MEMORY_OVERRIDES[region_dealer] = merged

    return {"ok": True, "report": build_dealer_report(region_dealer=region_dealer, override=merged)}


@router.delete("/overrides/{region_dealer}/moves")
async def reset_move_overrides(region_dealer: str) -> Dict[str, Any]:
    existing = await _get_override(region_dealer)
    existing.pop("move_overrides", None)
    db = _try_db()
    if db is not None:
        await db.report_overrides.update_one(
            {"region_dealer": region_dealer},
            {"$unset": {"move_overrides": ""}},
        )
    else:
        _MEMORY_OVERRIDES[region_dealer] = existing
    return {"ok": True, "report": build_dealer_report(region_dealer=region_dealer, override=existing)}


@router.get("/compliance")
async def get_summary_compliance(
    region: Optional[str] = None,
    status: Optional[str] = None,
    q: Optional[str] = None,
) -> Dict[str, Any]:
    overrides = await _get_all_overrides()
    res = compute_compliance_statuses(overrides)
    items = res["items"]
    if region and region != "ALL":
        items = [x for x in items if x["region"] == region]
    if status and status != "ALL":
        items = [x for x in items if x["status"] == status]
    if q:
        ql = q.strip().lower()
        items = [x for x in items if ql in x["regionDealer"].lower() or ql in x["dealer"].lower()]
    return {"kpi": res["kpi"], "items": items}


@router.get("/export/excel")
async def export_excel(
    dealer: str = Query(default="ALL"),
) -> Response:
    override = await _get_override(dealer)
    report = build_dealer_report(region_dealer=dealer, override=override)
    data = generate_excel_report_bytes(report)
    filename = f"CMFB_Market_Report_{dealer}_{report['reportDate']}.xlsx"
    return Response(
        content=data,
        media_type="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
        headers={"Content-Disposition": f'attachment; filename="{filename}"'},
    )
