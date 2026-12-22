import sqlite3
import threading
from datetime import datetime, timezone
from typing import Any
from uuid import uuid4

DEFAULT_CHAT_TITLE = "New Chat"


def _utc_now_iso() -> str:
    return datetime.now(timezone.utc).isoformat()


def make_title_from_message(content: str, max_length: int = 50) -> str:
    cleaned = " ".join(content.strip().split())
    if not cleaned:
        return DEFAULT_CHAT_TITLE
    if len(cleaned) <= max_length:
        return cleaned
    return cleaned[: max_length - 3].rstrip() + "..."


class ChatRepository:
    def __init__(self, conn: sqlite3.Connection) -> None:
        self._conn = conn
        self._lock = threading.Lock()

    def create_chat(self, user_id: str, title: str = DEFAULT_CHAT_TITLE) -> dict[str, Any]:
        chat_id = str(uuid4())
        thread_id = str(uuid4())
        now = _utc_now_iso()

        with self._lock:
            self._conn.execute(
                """
                INSERT INTO chats (chat_id, thread_id, user_id, title, created_at, updated_at)
                VALUES (?, ?, ?, ?, ?, ?)
                """,
                (chat_id, thread_id, user_id, title, now, now),
            )
            self._conn.commit()

        return {
            "chat_id": chat_id,
            "thread_id": thread_id,
            "user_id": user_id,
            "title": title,
            "created_at": now,
            "updated_at": now,
        }

    def list_chats(self, user_id: str | None = None) -> list[dict[str, Any]]:
        with self._lock:
            if user_id:
                rows = self._conn.execute(
                    """
                    SELECT chat_id, thread_id, user_id, title, created_at, updated_at
                    FROM chats
                    WHERE user_id = ?
                    ORDER BY updated_at DESC, created_at DESC
                    """,
                    (user_id,),
                ).fetchall()
            else:
                rows = self._conn.execute(
                    """
                    SELECT chat_id, thread_id, user_id, title, created_at, updated_at
                    FROM chats
                    ORDER BY updated_at DESC, created_at DESC
                    """
                ).fetchall()
        return [dict(row) for row in rows]

    def get_chat(self, chat_id: str) -> dict[str, Any] | None:
        with self._lock:
            row = self._conn.execute(
                """
                SELECT chat_id, thread_id, user_id, title, created_at, updated_at
                FROM chats
                WHERE chat_id = ?
                """,
                (chat_id,),
            ).fetchone()
        return dict(row) if row else None

    def get_messages(self, chat_id: str) -> list[dict[str, Any]]:
        with self._lock:
            rows = self._conn.execute(
                """
                SELECT id, chat_id, role, content, created_at
                FROM messages
                WHERE chat_id = ?
                ORDER BY created_at ASC, rowid ASC
                """,
                (chat_id,),
            ).fetchall()
        return [dict(row) for row in rows]

    def add_message(self, chat_id: str, role: str, content: str) -> dict[str, Any]:
        message_id = str(uuid4())
        now = _utc_now_iso()

        with self._lock:
            self._conn.execute(
                """
                INSERT INTO messages (id, chat_id, role, content, created_at)
                VALUES (?, ?, ?, ?, ?)
                """,
                (message_id, chat_id, role, content, now),
            )
            self._conn.execute(
                "UPDATE chats SET updated_at = ? WHERE chat_id = ?",
                (now, chat_id),
            )
            self._conn.commit()

        return {
            "id": message_id,
            "chat_id": chat_id,
            "role": role,
            "content": content,
            "created_at": now,
        }

    def update_title_if_default(self, chat_id: str, first_user_message: str) -> str:
        new_title = make_title_from_message(first_user_message)
        now = _utc_now_iso()

        with self._lock:
            row = self._conn.execute(
                "SELECT title FROM chats WHERE chat_id = ?",
                (chat_id,),
            ).fetchone()
            if not row:
                return new_title

            current_title = row["title"]
            if current_title == DEFAULT_CHAT_TITLE:
                self._conn.execute(
                    "UPDATE chats SET title = ?, updated_at = ? WHERE chat_id = ?",
                    (new_title, now, chat_id),
                )
                self._conn.commit()
                return new_title

            return current_title
