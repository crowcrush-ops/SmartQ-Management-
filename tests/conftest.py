import sys
from pathlib import Path
from uuid import uuid4
import pytest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "backend"))

from database import db
from database.db import init_db
from database.seed_data import seed_data


TEST_RUNTIME_DIR = ROOT / ".test-runtime"


@pytest.fixture(autouse=True)
def clean_database(monkeypatch):
    """Give every test a unique database without relying on Windows temp folders."""
    TEST_RUNTIME_DIR.mkdir(exist_ok=True)
    database_path = TEST_RUNTIME_DIR / f"smartq-test-{uuid4().hex}.db"
    monkeypatch.setattr(db, "DATABASE_PATH", database_path)
    init_db()
    seed_data()
    yield
