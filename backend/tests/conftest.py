"""Test app: SQLite in a temp dir, in-memory Redis (fakeredis), photo/voice models switched off."""
from __future__ import annotations

import sys
from pathlib import Path

import fakeredis
import pytest
from fastapi.testclient import TestClient

ROOT = Path(__file__).resolve().parents[2]
for p in (ROOT / "backend", ROOT / "engine"):
    if str(p) not in sys.path:
        sys.path.insert(0, str(p))

PATIENT = ("patient", "test-patient-password")
CLINICIAN = ("clinician", "test-clinician-password")


@pytest.fixture
def settings_env(tmp_path, monkeypatch):
    env = {
        "WARD_ENVIRONMENT": "test",
        "WARD_DATABASE_URL": f"sqlite:///{tmp_path / 'ward.db'}",
        "WARD_USE_MODELS": "false",
        "WARD_AUTO_CREATE_TABLES": "true",
        "WARD_UPLOADS_DIR": str(tmp_path / "uploads"),
        "WARD_DEMO_PATIENT_PASSWORD": PATIENT[1],
        "WARD_DEMO_CLINICIAN_PASSWORD": CLINICIAN[1],
        "WARD_LOGIN_FAILURES_PER_ACCOUNT": "5",
        "WARD_LOGIN_FAILURES_PER_CLIENT": "8",
    }
    for k, v in env.items():
        monkeypatch.setenv(k, v)
    from app.core.config import get_settings
    get_settings.cache_clear()
    yield tmp_path
    get_settings.cache_clear()


@pytest.fixture
def client(settings_env):
    from app.main import create_app
    fake = fakeredis.FakeRedis(decode_responses=True)
    with TestClient(create_app(redis_factory=lambda url: fake)) as c:
        yield c


def login(client: TestClient, who: tuple[str, str]) -> dict:
    r = client.post("/api/auth/login", json={"username": who[0], "password": who[1]})
    assert r.status_code == 200, r.text
    return r.json()


def run(client: TestClient, scenario: str | None = None, files=None, **form) -> dict:
    data = {k: v for k, v in {"scenario_id": scenario, **form}.items() if v is not None}
    r = client.post("/api/ward/runs", data=data, files=files)
    assert r.status_code == 201, r.text
    return r.json()
