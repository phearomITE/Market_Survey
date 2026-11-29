from __future__ import annotations

import json
from functools import lru_cache
from pathlib import Path
from typing import Any, Dict, List

from ..config import REPO_DIR

DATA_DIR = REPO_DIR / "app" / "web"


@lru_cache(maxsize=1)
def load_base_survey_json() -> Dict[str, Any]:
    path = DATA_DIR / "survey_2026_11_28.json"
    if not path.exists():
        return {"meta": {}, "dealers": [], "outlets": [], "reports": {}}
    return json.loads(path.read_text(encoding="utf-8"))


@lru_cache(maxsize=1)
def load_kml_territories_json() -> Dict[str, Any]:
    path = DATA_DIR / "kml_territories.json"
    if not path.exists():
        return {"scale": 10000, "dealers": [], "provinces": []}
    return json.loads(path.read_text(encoding="utf-8"))


@lru_cache(maxsize=1)
def load_kml_communes_json() -> Dict[str, Any]:
    path = DATA_DIR / "kml_communes.json"
    if not path.exists():
        return {}
    return json.loads(path.read_text(encoding="utf-8"))


async def seed_mongodb_if_empty(db: Any) -> Dict[str, int]:
    """Seed dealers and base survey metadata into MongoDB Atlas if collections are empty."""
    base = load_base_survey_json()
    inserted = {"dealers": 0, "submissions": 0}

    if await db.dealers.count_documents({}) == 0 and base.get("dealers"):
        dealer_docs: List[Dict[str, Any]] = []
        for d in base["dealers"]:
            rd = str(d.get("rd", ""))
            region, dealer = rd.split("-", 1) if "-" in rd else ("R1", rd)
            dealer_docs.append({
                "region_dealer": rd,
                "region": region,
                "dealer": dealer,
                "outlet_count": int(d.get("count", 0)),
            })
        if dealer_docs:
            await db.dealers.insert_many(dealer_docs)
            inserted["dealers"] = len(dealer_docs)

    return inserted
