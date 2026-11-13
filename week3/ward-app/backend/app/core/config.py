"""Application settings, read from WARD_* environment variables (or a .env file)."""
from __future__ import annotations

from functools import lru_cache
from pathlib import Path
from typing import Literal

from pydantic import SecretStr, model_validator
from pydantic_settings import BaseSettings, SettingsConfigDict

_DEV_SECRET = "dev-only-insecure-jwt-secret-change-me-0000000000"


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_prefix="WARD_", env_file=".env", extra="ignore")

    environment: Literal["development", "test", "production"] = "development"
    database_url: str = "sqlite:///./ward_dev.db"
    redis_url: str = "redis://localhost:6379/0"

    # sessions
    jwt_secret: SecretStr = SecretStr(_DEV_SECRET)
    jwt_algorithm: str = "HS256"
    session_minutes: int = 480
    cookie_name: str = "ward_session"
    cookie_secure: bool = False  # set true behind HTTPS

    # demo accounts (seeded at start-up if missing)
    demo_patient_password: SecretStr = SecretStr("ward-patient-demo")
    demo_clinician_password: SecretStr = SecretStr("ward-clinician-demo")

    # cognitive engine
    use_models: bool = True          # Food-101 ViT + Whisper tiny
    warm_models: bool = True         # load the models in the background at start-up
    auto_create_tables: bool = False  # tests / quick local runs; Docker uses Alembic

    # uploads and memory
    uploads_dir: Path = Path("./uploads")
    max_photo_bytes: int = 8 * 1024 * 1024
    max_voice_bytes: int = 10 * 1024 * 1024
    max_text_chars: int = 2000
    working_memory_ttl_seconds: int = 3 * 60 * 60

    # brute-force protection on /auth/login: failed attempts per account and per client address
    login_failures_per_account: int = 10
    login_failures_per_client: int = 50
    login_window_seconds: int = 300

    @model_validator(mode="after")
    def _require_real_secret_in_production(self) -> "Settings":
        if self.environment == "production":
            secret = self.jwt_secret.get_secret_value()
            if secret == _DEV_SECRET or len(secret) < 32:
                raise ValueError("WARD_JWT_SECRET must be a random value of at least 32 characters in production")
        return self


@lru_cache
def get_settings() -> Settings:
    return Settings()
