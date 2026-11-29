from __future__ import annotations

from typing import Optional

from motor.motor_asyncio import AsyncIOMotorClient, AsyncIOMotorDatabase

from .config import get_settings

_client: Optional[AsyncIOMotorClient] = None
_db: Optional[AsyncIOMotorDatabase] = None


async def connect_db() -> AsyncIOMotorDatabase:
    global _client, _db
    settings = get_settings()
    _client = AsyncIOMotorClient(
        settings.mongodb_uri,
        maxPoolSize=50,
        minPoolSize=5,
        serverSelectionTimeoutMS=5000,
    )
    _db = _client[settings.mongodb_db]
    await ensure_indexes(_db)
    return _db


async def close_db() -> None:
    global _client, _db
    if _client is not None:
        _client.close()
    _client = None
    _db = None


def get_db() -> AsyncIOMotorDatabase:
    if _db is None:
        raise RuntimeError("MongoDB database is not initialized")
    return _db


async def ensure_indexes(db: AsyncIOMotorDatabase) -> None:
    # Submissions collection: fast lookup by date, region, dealer, user, and GPS location
    await db.submissions.create_index([("report_date", -1), ("region_dealer", 1)])
    await db.submissions.create_index([("telegram_user_id", 1), ("created_at", -1)])
    await db.submissions.create_index([("region", 1), ("dealer", 1)])
    await db.submissions.create_index([("location_geo", "2dsphere")])

    # Dealers collection
    await db.dealers.create_index("region_dealer", unique=True)
    await db.dealers.create_index("region")

    # Communes collection
    await db.communes.create_index([("dealer_code", 1), ("commune", 1)])

    # Report overrides (per-dealer custom Move /10, Location of Visit, Issues/Suggestions, Comparison rows)
    await db.report_overrides.create_index("region_dealer", unique=True)

    # Presentation schedules
    await db.schedules.create_index([("scheduled_at", 1), ("status", 1)])
