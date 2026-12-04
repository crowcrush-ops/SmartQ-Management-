import sys
from pathlib import Path
import pytest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "backend"))

from database import db
from database.db import init_db
from database.seed_data import seed_data


@pytest.fixture(autouse=True)
def clean_database(tmp_path, monkeypatch):
    """Give every test a fresh database without touching the development data."""
    monkeypatch.setattr(db, "DATABASE_PATH", tmp_path / "smartq-test.db")
    init_db()
    seed_data()
    yield
