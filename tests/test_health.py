import os
import sys
from pathlib import Path

os.environ.setdefault("DATABASE_URL", "sqlite+aiosqlite:///./test.db")
os.environ.setdefault("REDIS_URL", "redis://localhost:6379/0")

sys.path.append(str(Path(__file__).resolve().parents[1]))

from fastapi.testclient import TestClient

from app.main import app


def test_health_ping():
    with TestClient(app) as client:
        response = client.get("/health/ping")
    assert response.status_code == 200
    assert response.json() == {"status": "ok"}
