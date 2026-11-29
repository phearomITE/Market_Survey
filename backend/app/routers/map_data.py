from __future__ import annotations

from typing import Any, Dict, Optional

from fastapi import APIRouter, Query

from ..services.seed_service import (
    load_base_survey_json,
    load_kml_communes_json,
    load_kml_territories_json,
)

router = APIRouter(prefix="/api/map", tags=["map"])


@router.get("/territories")
async def get_territories() -> Dict[str, Any]:
    return load_kml_territories_json()


@router.get("/communes")
async def get_communes(dealer: Optional[str] = Query(default=None)) -> Dict[str, Any]:
    communes = load_kml_communes_json()
    if dealer and dealer != "ALL":
        code = dealer.split("-")[-1] if "-" in dealer else dealer
        return {code: communes.get(code, [])}
    return communes


@router.get("/outlets")
async def get_map_outlets(
    dealer: Optional[str] = Query(default=None),
    region: Optional[str] = Query(default=None),
) -> Dict[str, Any]:
    base = load_base_survey_json()
    outlets = base.get("outlets", [])
    if dealer and dealer != "ALL":
        d_upper = dealer.upper()
        outlets = [o for o in outlets if str(o.get("rd", "")).upper() == d_upper or str(o.get("d", "")).upper() == d_upper]
    elif region and region != "ALL":
        r_upper = region.upper()
        outlets = [o for o in outlets if str(o.get("r", "")).upper() == r_upper]
    return {
        "meta": base.get("meta", {}),
        "total": len(outlets),
        "outlets": outlets,
    }
