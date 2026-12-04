"""Vercel entrypoint for the SmartQ Flask application.

The application code remains in ``backend/app.py``.  Vercel detects this
root-level module and imports the WSGI application named ``app``.
"""
import sys
from pathlib import Path


BACKEND_DIR = Path(__file__).resolve().parent / "backend"
sys.path.insert(0, str(BACKEND_DIR))

from backend.app import app  # noqa: E402,F401
