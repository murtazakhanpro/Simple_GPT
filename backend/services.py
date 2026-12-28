import logging
from typing import Any

from langchain_core.messages import AIMessage, HumanMessage
from langgraph.store.sqlite import SqliteStore

from config.settings import Settings
from database.repository import ChatRepository
from memory.store import read_memories

logger = logging.getLogger(__name__)


class ChatNotFoundError(Exception):
    """Raised when a requested chat_id does not exist."""


class LLMServiceError(Exception):
    """Raised when invoking Gemini via LangGraph fails."""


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

    def send_message(self, chat_id: str, content: str) -> dict[str, Any]:
        chat = self._repository.get_chat(chat_id)
        if not chat:
            raise ChatNotFoundError(f"Chat '{chat_id}' was not found.")

        config = {
            "configurable": {
                "thread_id": chat["thread_id"],
                "user_id": chat["user_id"],
            }
        }

        try:
            # Pass only the new user message; SqliteSaver restores earlier thread messages.
            result = self._workflow.invoke(
                {"messages": [HumanMessage(content=content)]},
                config=config,
            )
        except Exception as exc:
            logger.exception("Gemini workflow invocation failed for chat %s: %s", chat_id, exc)
            raise LLMServiceError(f"Failed to generate response from Gemini: {exc}") from exc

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
