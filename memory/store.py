import sqlite3
from typing import Any

from langgraph.store.sqlite import SqliteStore


def memory_namespace(user_id: str) -> tuple[str, str]:
    return ("memories", user_id)


def create_memory_store(database_path: str) -> tuple[SqliteStore, sqlite3.Connection]:
    conn = sqlite3.connect(database_path, check_same_thread=False, timeout=30.0)
    conn.execute("PRAGMA busy_timeout = 30000;")
    conn.execute("PRAGMA journal_mode = WAL;")
    store = SqliteStore(conn)
    store.setup()
    conn.commit()
    return store, conn


def read_memories(store: SqliteStore, user_id: str, limit: int = 100) -> list[dict[str, Any]]:
    items = store.search(memory_namespace(user_id), limit=limit)
    results: list[dict[str, Any]] = []
    for item in items:
        value = item.value if isinstance(item.value, dict) else {"fact": str(item.value)}
        fact = value.get("fact", "").strip()
        if fact:
            results.append(
                {
                    "key": item.key,
                    "fact": fact,
                    "created_at": str(item.created_at) if item.created_at else None,
                    "updated_at": str(item.updated_at) if item.updated_at else None,
                }
            )
    return results
