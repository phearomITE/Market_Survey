from __future__ import annotations

from functools import lru_cache
from pathlib import Path
from typing import List

from pydantic_settings import BaseSettings, SettingsConfigDict

ROOT_DIR = Path(__file__).resolve().parents[1]  # backend/
REPO_DIR = Path(__file__).resolve().parents[2]  # Market_Survey_Git/


class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        env_file=str(ROOT_DIR / ".env"),
        env_file_encoding="utf-8",
        extra="ignore",
    )

    app_name: str = "CMFB Market Survey API v2"
    mongodb_uri: str = "mongodb://localhost:27017"
    mongodb_db: str = "cmfb_market_survey"
    telegram_bot_token: str = ""
    admin_telegram_ids: str = "5400514256"
    admin_usernames: str = "phearom6996"
    cors_origins: str = "http://localhost:3000,http://127.0.0.1:3000,https://cmfb-market-survey.cmfb-survey.workers.dev"

    @property
    def admin_id_set(self) -> set[int]:
        out: set[int] = set()
        for part in self.admin_telegram_ids.split(","):
            part = part.strip()
            if part.isdigit():
                out.add(int(part))
        return out

    @property
    def admin_username_set(self) -> set[str]:
        return {p.strip().lower().lstrip("@") for p in self.admin_usernames.split(",") if p.strip()}

    @property
    def cors_origin_list(self) -> List[str]:
        return [o.strip() for o in self.cors_origins.split(",") if o.strip()]


@lru_cache
def get_settings() -> Settings:
    return Settings()
