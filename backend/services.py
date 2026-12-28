import logging
from typing import Any

from langchain_core.messages import AIMessage, HumanMessage, SystemMessage
from langgraph.store.sqlite import SqliteStore

from backend.auth import (
    create_access_token,
    generate_verification_code,
    hash_password,
    verify_password,
)
from config.settings import Settings
from database.repository import ChatRepository, UserRepository
from llm.gemini_client import (
    DOOMSDAY_SYSTEM_PROMPT,
    create_gemini_llm,
    reset_request_gemini_api_key,
    set_request_gemini_api_key,
)
from memory.store import read_memories

logger = logging.getLogger(__name__)


class ChatNotFoundError(Exception):
    """Raised when a requested chat_id does not exist."""


class ForbiddenAccessError(Exception):
    """Raised when a user tries to access another user's resource."""


class AuthError(Exception):
    """Raised on invalid authentication credentials or verification code."""


class UnverifiedAccountError(Exception):
    """Raised when a user tries to log in before verifying their account."""


class ConflictError(Exception):
    """Raised when username or email is already registered."""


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


class AuthService:
    def __init__(self, settings: Settings, user_repository: UserRepository) -> None:
        self._settings = settings
        self._users = user_repository

    def signup(self, username: str, email: str, password: str) -> dict[str, Any]:
        clean_username = username.strip()
        clean_email = email.strip().lower()

        if self._users.get_by_email(clean_email):
            raise ConflictError("An account with this email already exists.")
        if self._users.get_by_username(clean_username):
            raise ConflictError("This username is already taken.")

        password_hash = hash_password(password)
        verification_code = generate_verification_code()
        self._users.create_user(
            username=clean_username,
            email=clean_email,
            password_hash=password_hash,
            verification_code=verification_code,
        )
        logger.info(
            "New signup registered for user=%s (demo_verification_code=%s)",
            clean_username,
            verification_code,
        )
        return {
            "status": "pending_verification",
            "message": "Account created. Enter the 6-digit verification code to activate your account.",
            "username": clean_username,
            "email": clean_email,
            "verification_code": verification_code,
        }

    def verify(self, email: str, verification_code: str) -> dict[str, str]:
        clean_email = email.strip().lower()
        clean_code = verification_code.strip()

        user = self._users.get_by_email(clean_email)
        if not user:
            raise AuthError("Invalid email or verification code.")
        if user.get("is_verified"):
            return {
                "status": "verified",
                "message": "Account is already verified.",
                "email": clean_email,
            }
        if str(user.get("verification_code") or "") != clean_code:
            raise AuthError("Invalid verification code.")

        self._users.mark_verified(user["id"])
        logger.info("Account verified for email=%s", clean_email)
        return {
            "status": "verified",
            "message": "Account verified successfully. You can now log in.",
            "email": clean_email,
        }

    def login(self, identifier: str, password: str) -> dict[str, str]:
        clean_id = identifier.strip()
        user = (
            self._users.get_by_email(clean_id)
            if "@" in clean_id
            else self._users.get_by_username(clean_id)
        )
        if not user or not verify_password(password, user["password_hash"]):
            raise AuthError("Invalid credentials.")
        if not user.get("is_verified"):
            logger.warning("Blocked unverified login attempt for user=%s", user["username"])
            raise UnverifiedAccountError(
                "Your account is not verified yet. Please verify your email with the 6-digit code first."
            )

        token = create_access_token(
            user_id=user["id"],
            username=user["username"],
            secret_key=self._settings.secret_key,
        )
        logger.info("Login succeeded for user=%s (user_id=%s)", user["username"], user["id"])
        return {
            "access_token": token,
            "token_type": "bearer",
            "user_id": user["id"],
            "username": user["username"],
        }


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

    def _require_owned_chat(self, chat_id: str, user_id: str) -> dict[str, Any]:
        chat = self._repository.get_chat(chat_id)
        if not chat:
            raise ChatNotFoundError("Chat not found")
        if str(chat["user_id"]) != str(user_id):
            logger.warning(
                "Blocked unauthorized access: user_id=%s attempted to access chat_id=%s",
                user_id,
                chat_id,
            )
            raise ForbiddenAccessError("You do not have permission to access this chat.")
        return chat

    def create_chat(self, user_id: str) -> dict[str, Any]:
        return self._repository.create_chat(user_id=user_id)

    def list_chats(self, user_id: str) -> list[dict[str, Any]]:
        return self._repository.list_chats(user_id=user_id)

    def get_chat_messages(self, chat_id: str, user_id: str) -> list[dict[str, Any]]:
        self._require_owned_chat(chat_id, user_id)
        logger.info("DB query: loading messages for chat_id=%s (user_id=%s)", chat_id, user_id)
        return self._repository.get_messages(chat_id)

    def send_message(
        self,
        chat_id: str,
        content: str,
        user_id: str,
        custom_gemini_api_key: str | None = None,
    ) -> dict[str, Any]:
        chat = self._require_owned_chat(chat_id, user_id)

        cleaned_custom_key = (custom_gemini_api_key or "").strip() or None
        config = {
            "configurable": {
                "thread_id": chat["thread_id"],
                "user_id": user_id,
            }
        }
        if cleaned_custom_key:
            logger.info("Using custom session Gemini API key (user_id=%s)", user_id)
        else:
            logger.info("Using default .env Gemini API key (user_id=%s)", user_id)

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

    def guest_chat(
        self,
        messages: list[dict[str, str]],
        custom_gemini_api_key: str | None = None,
    ) -> str:
        """Stateless ephemeral chat for Guest Mode. Never writes to SQLite."""
        cleaned_custom_key = (custom_gemini_api_key or "").strip() or None
        llm = create_gemini_llm(
            self._settings,
            temperature=0.7,
            api_key=cleaned_custom_key,
        )
        lc_messages: list[Any] = [SystemMessage(content=DOOMSDAY_SYSTEM_PROMPT)]
        for msg in messages:
            role = (msg.get("role") or "user").strip().lower()
            text = (msg.get("content") or "").strip()
            if not text:
                continue
            if role == "assistant":
                lc_messages.append(AIMessage(content=text))
            else:
                lc_messages.append(HumanMessage(content=text))

        logger.info("Processing stateless Guest Mode chat request (%d turns)", len(lc_messages) - 1)
        try:
            response = llm.invoke(lc_messages)
        except Exception as exc:
            if _is_invalid_api_key_error(exc):
                logger.warning("Guest Gemini request rejected due to invalid or expired API key")
                raise InvalidAPIKeyError(
                    "Invalid or expired Gemini API key. Please check your key in API Key Settings and try again."
                ) from exc
            logger.error("Guest Gemini invocation failed: %s", type(exc).__name__)
            raise LLMServiceError("Failed to generate response from Gemini. Please try again.") from exc

        ai_text = self._extract_latest_ai_text({"messages": [response]})
        if not ai_text:
            raise LLMServiceError("Gemini returned an empty response.")
        return ai_text

    def get_memory(self, user_id: str) -> dict[str, Any]:
        logger.info("DB query: reading permanent memory for user_id=%s", user_id)
        return {
            "user_id": user_id,
            "memories": read_memories(self._store, user_id=user_id),
        }

    def delete_chat(self, chat_id: str, user_id: str) -> dict[str, str]:
        self._require_owned_chat(chat_id, user_id)
        deleted = self._repository.delete_chat(chat_id, user_id=user_id)
        if not deleted:
            raise ChatNotFoundError("Chat not found")
        logger.info("Deleted chat_id=%s (user_id=%s) and associated checkpoints", chat_id, user_id)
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
