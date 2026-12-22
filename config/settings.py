import os
from dataclasses import dataclass
from pathlib import Path

from dotenv import load_dotenv

BASE_DIR = Path(__file__).resolve().parent.parent
load_dotenv(BASE_DIR / ".env")

DEFAULT_USER_ID = "user_001"


@dataclass(frozen=True)
class Settings:
    groq_api_key: str
    groq_model: str
    database_path: str
    backend_url: str
    default_user_id: str = DEFAULT_USER_ID


def get_settings(require_groq_key: bool = True) -> Settings:
    groq_api_key = os.getenv("GROQ_API_KEY", "").strip()
    groq_model = os.getenv("GROQ_MODEL", "openai/gpt-oss-120b").strip()
    database_path = os.getenv("DATABASE_PATH", "chat.db").strip()
    backend_url = os.getenv("BACKEND_URL", "http://127.0.0.1:8000").strip().rstrip("/")

    if require_groq_key and (not groq_api_key or groq_api_key == "your_key_here"):
        raise RuntimeError(
            "GROQ_API_KEY is missing or not configured. "
            "Please set a valid GROQ_API_KEY in your .env file before starting the backend."
        )

    if not groq_model:
        groq_model = "openai/gpt-oss-120b"

    return Settings(
        groq_api_key=groq_api_key,
        groq_model=groq_model,
        database_path=database_path,
        backend_url=backend_url,
        default_user_id=DEFAULT_USER_ID,
    )
