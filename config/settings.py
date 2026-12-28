import os
from dataclasses import dataclass
from pathlib import Path

from dotenv import load_dotenv

BASE_DIR = Path(__file__).resolve().parent.parent
load_dotenv(BASE_DIR / ".env")

DEFAULT_USER_ID = "user_001"


@dataclass(frozen=True)
class Settings:
    gemini_api_key: str
    gemini_model: str
    database_path: str
    backend_url: str
    secret_key: str
    default_user_id: str = DEFAULT_USER_ID


def get_settings(require_gemini_key: bool = True) -> Settings:
    gemini_api_key = (
        os.getenv("GEMINI_API_KEY", "").strip()
        or os.getenv("GOOGLE_API_KEY", "").strip()
    )
    gemini_model = os.getenv("GEMINI_MODEL", "gemini-3.5-flash-lite").strip()
    database_path = os.getenv("DATABASE_PATH", "chat.db").strip()
    backend_url = os.getenv("BACKEND_URL", "http://127.0.0.1:8000").strip().rstrip("/")
    secret_key = os.getenv("SECRET_KEY", "").strip() or "doomsday-gpt-local-secret-change-in-prod"

    if require_gemini_key and (not gemini_api_key or gemini_api_key == "your_key_here"):
        raise RuntimeError(
            "GEMINI_API_KEY is missing or not configured. "
            "Please set a valid GEMINI_API_KEY in your .env file before starting the backend."
        )

    if not gemini_model:
        gemini_model = "gemini-3.5-flash-lite"

    return Settings(
        gemini_api_key=gemini_api_key,
        gemini_model=gemini_model,
        database_path=database_path,
        backend_url=backend_url,
        secret_key=secret_key,
        default_user_id=DEFAULT_USER_ID,
    )
