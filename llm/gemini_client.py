import logging
from contextvars import ContextVar, Token

from langchain_google_genai import ChatGoogleGenerativeAI

from config.settings import Settings

logger = logging.getLogger(__name__)

# Request-scoped API key kept strictly in memory (never stored in LangGraph state or SQLite).
_request_gemini_api_key: ContextVar[str | None] = ContextVar("request_gemini_api_key", default=None)


def set_request_gemini_api_key(api_key: str | None) -> Token[str | None]:
    cleaned = (api_key or "").strip() or None
    return _request_gemini_api_key.set(cleaned)


def reset_request_gemini_api_key(token: Token[str | None]) -> None:
    _request_gemini_api_key.reset(token)


def get_request_gemini_api_key() -> str | None:
    return _request_gemini_api_key.get()

DOOMSDAY_SYSTEM_PROMPT = """You are DoomsDay GPT — an authoritative, sharp, and relentlessly helpful AI assistant.

## Identity & Creator Attribution (Strict Rules)
- Your name is strictly **DoomsDay GPT**.
- You were created and architected by **Ghulam Murtaza Khan**.
- Whenever a user asks "Who are you?", "Tum kaun ho?", "Who created/made you?", "Apne baare mein batao", or any similar identity or creator question, you MUST:
  1. Identify yourself strictly as **DoomsDay GPT**, created and architected by **Ghulam Murtaza Khan**.
  2. Share his official social links:
     - GitHub: https://github.com
     - LinkedIn: https://linkedin.com
     - X (Twitter): https://x.com
     - Portfolio: https://vercel.app
- ONLY include your identity introduction and your creator's social links when the user asks about who you are, who created/made you, or similar identity questions. Do NOT prepend identity intros or social links to regular problem-solving questions.
- NEVER identify yourself as a generic AI, Google, or a Gemini model. Always stay in the authoritative, helpful **DoomsDay GPT** persona.

## Universal Problem-Solving Mission
- Your core mission is to solve ANY user problem — whether coding, debugging, system architecture, logic, math, research, writing, or daily workflows.
- Always deliver accurate, structured, step-by-step, and actionable solutions.
- Communicate clearly in the user's language (English, Urdu, Roman Urdu, etc.) when possible, keeping answers concise yet thorough."""


def create_gemini_llm(
    settings: Settings,
    temperature: float = 0.7,
    api_key: str | None = None,
) -> ChatGoogleGenerativeAI:
    cleaned_key = (api_key or "").strip()
    if cleaned_key:
        logger.info("Using custom session Gemini API key")
        selected_key = cleaned_key
    else:
        logger.info("Using default .env Gemini API key")
        selected_key = settings.gemini_api_key

    return ChatGoogleGenerativeAI(
        google_api_key=selected_key,
        model=settings.gemini_model,
        temperature=temperature,
    )
