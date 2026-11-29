from __future__ import annotations

from typing import Any, Dict, Optional

from fastapi import APIRouter, Header, Query

from ..config import get_settings

router = APIRouter(prefix="/api", tags=["telegram"])


@router.get("/me")
async def get_current_user(
    x_telegram_user_id: Optional[int] = Header(default=None),
    x_telegram_username: Optional[str] = Header(default=None),
    admin_id: Optional[int] = Query(default=None),
) -> Dict[str, Any]:
    settings = get_settings()
    uid = x_telegram_user_id or admin_id or 0
    uname = (x_telegram_username or "").strip().lower().lstrip("@")
    is_admin = (uid in settings.admin_id_set) or (uname in settings.admin_username_set)
    return {
        "userId": uid,
        "username": uname or None,
        "isAdmin": is_admin,
        "role": "admin" if is_admin else "field",
        "allowedTabs": ["report", "map", "summary"] if is_admin else ["new", "history"],
    }


@router.post("/telegram/webhook")
async def telegram_webhook(update: Dict[str, Any]) -> Dict[str, Any]:
    """Webhook entrypoint for @Mini_App_Survey_Market_Bot commands (/start, /stats, /check_summary)."""
    msg = update.get("message") or {}
    text = str(msg.get("text") or "").strip()
    return {"ok": True, "received": bool(text)}
