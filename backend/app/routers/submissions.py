from __future__ import annotations

from datetime import datetime, timezone
from typing import Any, Dict, List, Optional
from uuid import uuid4

from fastapi import APIRouter, Header, HTTPException, Query

from ..config import get_settings
from ..database import get_db
from ..schemas import SubmissionCreate

router = APIRouter(prefix="/api/submissions", tags=["submissions"])

# Fallback in-memory store when MongoDB Atlas URI is not yet configured
_MEMORY_SUBMISSIONS: List[Dict[str, Any]] = []


def _try_db():
    try:
        return get_db()
    except RuntimeError:
        return None


@router.get("")
async def list_submissions(
    limit: int = Query(default=200, ge=1, le=1000),
    region_dealer: Optional[str] = None,
    x_telegram_user_id: Optional[int] = Header(default=None),
) -> Dict[str, Any]:
    settings = get_settings()
    is_admin = x_telegram_user_id in settings.admin_id_set if x_telegram_user_id else False
    db = _try_db()

    if db is not None:
        query: Dict[str, Any] = {}
        if region_dealer and region_dealer != "ALL":
            query["region_dealer"] = region_dealer
        if not is_admin and x_telegram_user_id:
            query["telegram_user_id"] = x_telegram_user_id
        cursor = db.submissions.find(query, {"_id": 0}).sort("created_at", -1).limit(limit)
        items = await cursor.to_list(length=limit)
        return {"items": items, "total": len(items), "storage": "mongodb"}

    items = list(_MEMORY_SUBMISSIONS)
    if region_dealer and region_dealer != "ALL":
        items = [x for x in items if x.get("region_dealer") == region_dealer]
    if not is_admin and x_telegram_user_id:
        items = [x for x in items if x.get("telegram_user_id") == x_telegram_user_id]
    return {"items": items[:limit], "total": len(items), "storage": "memory"}


@router.post("", status_code=201)
async def create_submission(
    payload: SubmissionCreate,
    x_telegram_user_id: Optional[int] = Header(default=None),
    x_telegram_username: Optional[str] = Header(default=None),
) -> Dict[str, Any]:
    now_iso = datetime.now(timezone.utc).isoformat()
    sub_id = str(uuid4())
    region = payload.region.upper().strip()
    dealer = payload.dealer.upper().strip()
    region_dealer = f"{region}-{dealer}"

    doc = payload.model_dump()
    doc.update({
        "id": sub_id,
        "region": region,
        "dealer": dealer,
        "region_dealer": region_dealer,
        "telegram_user_id": x_telegram_user_id,
        "telegram_username": x_telegram_username,
        "created_at": now_iso,
        "updated_at": now_iso,
    })
    if payload.latitude is not None and payload.longitude is not None:
        doc["location_geo"] = {
            "type": "Point",
            "coordinates": [payload.longitude, payload.latitude],
        }

    db = _try_db()
    if db is not None:
        await db.submissions.insert_one(dict(doc))
    else:
        _MEMORY_SUBMISSIONS.insert(0, doc)

    return {"ok": True, "id": sub_id, "item": doc}


@router.delete("/{submission_id}")
async def delete_submission(submission_id: str) -> Dict[str, Any]:
    db = _try_db()
    if db is not None:
        res = await db.submissions.delete_one({"id": submission_id})
        if res.deleted_count == 0:
            raise HTTPException(status_code=404, detail="Submission not found")
        return {"ok": True, "id": submission_id}

    before = len(_MEMORY_SUBMISSIONS)
    _MEMORY_SUBMISSIONS[:] = [x for x in _MEMORY_SUBMISSIONS if x.get("id") != submission_id]
    if len(_MEMORY_SUBMISSIONS) == before:
        raise HTTPException(status_code=404, detail="Submission not found")
    return {"ok": True, "id": submission_id}
