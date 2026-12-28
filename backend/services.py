import logging
from typing import Any

from langchain_core.messages import AIMessage, HumanMessage
from langgraph.store.sqlite import SqliteStore

from config.settings import Settings
from database.repository import ChatRepository
from llm.gemini_client import reset_request_gemini_api_key, set_request_gemini_api_key
from memory.store import read_memories

logger = logging.getLogger(__name__)


class ChatNotFoundError(Exception):
    """Raised when a requested chat_id does not exist."""


class LLMServiceError(Exception):
    """Raised when invoking Gemini via LangGraph fails."""


class InvalidAPIKeyError(Exception):
    """Raised when a Gemini API key is invalid, unauthorized, or expired."""


_INVALID_KEY_MARKERS = (
    "api_key_invalid",
    "api key not valid",
    "invalid api key",
    "invalid_argument",
    "api_key_expired",
    "api key expired",
    "unauthenticated",
    "permission_denied",
    "401",
    "unauthorized",
)


def _is_invalid_api_key_error(exc: Exception) -> bool:
    text = str(exc).lower()
    return any(marker in text for marker in _INVALID_KEY_MARKERS)


class ChatService:
    def __init__(
        self,
        settings: Settings,
        repository: ChatRepository,
        workflow: Any,
        store: SqliteStore,
    ) -> None:
        self._settings = settings
        self._repository = repository
        self._workflow = workflow
        self._store = store

    def create_chat(self) -> dict[str, Any]:
        return self._repository.create_chat(user_id=self._settings.default_user_id)

    def list_chats(self) -> list[dict[str, Any]]:
        return self._repository.list_chats(user_id=self._settings.default_user_id)

    def get_chat_messages(self, chat_id: str) -> list[dict[str, Any]]:
        chat = self._repository.get_chat(chat_id)
        if not chat:
            raise ChatNotFoundError(f"Chat '{chat_id}' was not found.")
        return self._repository.get_messages(chat_id)

    def send_message(
        self,
        chat_id: str,
        content: str,
        custom_gemini_api_key: str | None = None,
    ) -> dict[str, Any]:
        chat = self._repository.get_chat(chat_id)
        if not chat:
            raise ChatNotFoundError(f"Chat '{chat_id}' was not found.")

        cleaned_custom_key = (custom_gemini_api_key or "").strip() or None
        config = {
            "configurable": {
                "thread_id": chat["thread_id"],
                "user_id": chat["user_id"],
            }
        }
        if cleaned_custom_key:
            logger.info("Using custom session Gemini API key")
        else:
            logger.info("Using default .env Gemini API key")

        key_token = set_request_gemini_api_key(cleaned_custom_key)
        try:
            # Pass only the new user message; SqliteSaver restores earlier thread messages.
            result = self._workflow.invoke(
                {"messages": [HumanMessage(content=content)]},
                config=config,
            )
        except Exception as exc:
            if _is_invalid_api_key_error(exc):
                logger.warning("Gemini request rejected due to invalid or expired API key (chat=%s)", chat_id)
                raise InvalidAPIKeyError(
                    "Invalid or expired Gemini API key. Please check your key in API Key Settings and try again."
                ) from exc
            logger.error("Gemini workflow invocation failed for chat %s: %s", chat_id, type(exc).__name__)
            raise LLMServiceError("Failed to generate response from Gemini. Please try again.") from exc
        finally:
            reset_request_gemini_api_key(key_token)

        ai_text = self._extract_latest_ai_text(result)
        if not ai_text:
            raise LLMServiceError("Gemini returned an empty response.")

        user_message = self._repository.add_message(chat_id=chat_id, role="user", content=content)
        assistant_message = self._repository.add_message(
            chat_id=chat_id,
            role="assistant",
            content=ai_text,
        )
        title = self._repository.update_title_if_default(chat_id=chat_id, first_user_message=content)

        return {
            "chat_id": chat_id,
            "title": title,
            "user_message": user_message,
            "assistant_message": assistant_message,
        }

    def get_memory(self) -> dict[str, Any]:
        user_id = self._settings.default_user_id
        return {
            "user_id": user_id,
            "memories": read_memories(self._store, user_id=user_id),
        }

    def delete_chat(self, chat_id: str) -> dict[str, str]:
        deleted = self._repository.delete_chat(chat_id)
        if not deleted:
            raise ChatNotFoundError("Chat not found")
        logger.info("Deleted chat_id=%s and associated checkpoints", chat_id)
        return {"status": "deleted", "chat_id": chat_id}

    @staticmethod
    def _extract_latest_ai_text(result: dict[str, Any]) -> str:
        messages = result.get("messages", [])
        for message in reversed(messages):
            if isinstance(message, AIMessage):
                content = message.content
                if isinstance(content, str):
                    return content.strip()
                if isinstance(content, list):
                    parts = []
                    for block in content:
                        if isinstance(block, str):
                            parts.append(block)
                        elif isinstance(block, dict) and isinstance(block.get("text"), str):
                            parts.append(block["text"])
                    return "\n".join(parts).strip()
                return str(content).strip()
        return ""
