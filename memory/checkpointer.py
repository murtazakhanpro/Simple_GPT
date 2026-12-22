import sqlite3

from langgraph.checkpoint.sqlite import SqliteSaver


def create_checkpointer(database_path: str) -> tuple[SqliteSaver, sqlite3.Connection]:
    conn = sqlite3.connect(database_path, check_same_thread=False, timeout=30.0)
    conn.execute("PRAGMA busy_timeout = 30000;")
    conn.execute("PRAGMA journal_mode = WAL;")
    checkpointer = SqliteSaver(conn)
    checkpointer.setup()
    conn.commit()
    return checkpointer, conn
