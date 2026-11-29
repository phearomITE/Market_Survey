from __future__ import annotations

from datetime import datetime, timezone
from typing import Any, Dict, List, Literal, Optional

from pydantic import BaseModel, Field


class NcpStockEntry(BaseModel):
    status: Literal["no_sale", "sale", "fast_sale"]
    volume: Optional[int] = Field(default=None, ge=0)


class ProductEntry(BaseModel):
    available: bool = False
    move: Optional[int] = Field(default=None, ge=0, le=10)
    bbe: Optional[str] = None


class SubmissionCreate(BaseModel):
    region: str = Field(..., min_length=2, max_length=10)
    dealer: str = Field(..., min_length=1, max_length=32)
    report_type: Literal["GT"] = "GT"
    outlet_type: Literal["Wholesale", "Drink Shop", "Wet Market", "Trolley"] = "Drink Shop"
    outlet_name: str = Field(..., min_length=1, max_length=200)
    phone: Optional[str] = None
    province: Optional[str] = None
    district: Optional[str] = None
    commune: Optional[str] = None
    commune_kh: Optional[str] = None
    latitude: Optional[float] = None
    longitude: Optional[float] = None
    report_date: str = Field(default_factory=lambda: datetime.now(timezone.utc).strftime("%Y-%m-%d"))
    ncp_stock: Dict[str, NcpStockEntry] = Field(default_factory=dict)
    products: Dict[str, ProductEntry] = Field(default_factory=dict)
    key_issues_detail: str = ""
    initiative_idea_suggestion: str = ""
    raw_payload: Dict[str, Any] = Field(default_factory=dict)


class SubmissionOut(SubmissionCreate):
    id: str
    region_dealer: str
    telegram_user_id: Optional[int] = None
    telegram_username: Optional[str] = None
    created_at: str
    updated_at: str


class ReportOverrideUpdate(BaseModel):
    location: Optional[str] = None
    move_overrides: Optional[Dict[str, Optional[int]]] = None
    issues: Optional[List[str]] = None
    suggestions: Optional[List[str]] = None
    comparison_own_products: Optional[List[str]] = None


class ScheduleCreate(BaseModel):
    title: str
    scheduled_at: str
    chat_id: Optional[int] = None
    notes: str = ""
