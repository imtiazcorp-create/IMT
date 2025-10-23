from __future__ import annotations

from functools import lru_cache

from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", env_file_encoding="utf-8")
    app_name: str = "EduApp Engine v2.5"
    database_url: str = "postgresql+asyncpg://postgres:postgres@localhost:5432/eduapp"
    redis_url: str = "redis://localhost:6379/0"
    max_per_job: int = 300
    daily_cap: int = 2000
    hv_max_per_job: int = 1000
    hv_daily_cap: int = 10000


@lru_cache
def get_settings() -> Settings:
    return Settings()
