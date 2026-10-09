"""Application settings loaded from environment variables and the project .env file."""

import os
from pathlib import Path

from dotenv import load_dotenv

PROJECT_ROOT = Path(__file__).resolve().parents[1]
load_dotenv(PROJECT_ROOT / ".env")

GROQ_API_KEY = os.getenv("GROQ_API_KEY", "")
GROQ_MODEL = os.getenv("GROQ_MODEL", "llama-3.3-70b-versatile")
API_BASE_URL = os.getenv("API_BASE_URL", "http://localhost:8000")
DATABASE_PATH = PROJECT_ROOT / "data" / "processed" / "financial_rag.sqlite3"
RAW_DATA_PATH = PROJECT_ROOT / "data" / "raw"
MAX_UPLOAD_BYTES = 20 * 1024 * 1024
CHUNK_SIZE = 1200
CHUNK_OVERLAP = 200
