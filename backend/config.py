from pathlib import Path
import os

BASE_DIR = Path(__file__).resolve().parent
DATA_DIR = BASE_DIR / "data"
DATABASE_PATH = DATA_DIR / "smartq.db"
DEFAULT_CONSULT_MINUTES = 12
SECRET_KEY = os.getenv("SECRET_KEY", "dev-change-this-secret")
GROQ_API_KEY = os.getenv("GROQ_API_KEY", "")
GROQ_MODEL = os.getenv("GROQ_MODEL", "llama-3.1-8b-instant")

# Change these in .env before using the application outside a classroom/demo.
RECEPTIONIST_USERNAME = os.getenv("RECEPTIONIST_USERNAME", "receptionist")
RECEPTIONIST_PASSWORD = os.getenv("RECEPTIONIST_PASSWORD", "smartq123")
ADMIN_USERNAME = os.getenv("ADMIN_USERNAME", "admin")
ADMIN_PASSWORD = os.getenv("ADMIN_PASSWORD", "admin123")
