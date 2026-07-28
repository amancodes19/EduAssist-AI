"""SQLite persistence helpers for Streamlit-safe, short-lived connections."""

from __future__ import annotations

import sqlite3
from contextlib import contextmanager
from pathlib import Path
from typing import Iterator

from config import get_database_path


DATABASE_PATH: Path = get_database_path()
DB_NAME = str(DATABASE_PATH)  # Compatibility alias for older imports.


class DatabaseError(RuntimeError):
    """A database problem that can be shown safely in the UI."""


def _ensure_database_directory() -> None:
    try:
        DATABASE_PATH.parent.mkdir(parents=True, exist_ok=True)
    except OSError as exc:
        raise DatabaseError("EduAssist could not create its data folder.") from exc


def get_connection() -> sqlite3.Connection:
    """Open a new SQLite connection; callers must close it."""
    _ensure_database_directory()
    try:
        connection = sqlite3.connect(DATABASE_PATH, timeout=10)
        connection.row_factory = sqlite3.Row
        connection.execute("PRAGMA foreign_keys = ON")
        connection.execute("PRAGMA busy_timeout = 5000")
        return connection
    except sqlite3.Error as exc:
        raise DatabaseError("EduAssist could not open its local database.") from exc


@contextmanager
def database_connection() -> Iterator[sqlite3.Connection]:
    """Yield a transaction, committing on success and always closing it."""
    connection = get_connection()
    try:
        yield connection
        connection.commit()
    except Exception:
        connection.rollback()
        raise
    finally:
        connection.close()


def _column_exists(connection: sqlite3.Connection, table: str, column: str) -> bool:
    return any(row["name"] == column for row in connection.execute(f"PRAGMA table_info({table})"))


def create_database() -> None:
    """Create and minimally migrate the schema without deleting existing data."""
    try:
        with database_connection() as connection:
            connection.execute("PRAGMA journal_mode = WAL")
            connection.execute(
                """
                CREATE TABLE IF NOT EXISTS users (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    username TEXT NOT NULL UNIQUE,
                    password BLOB NOT NULL,
                    created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
                )
                """
            )
            connection.execute(
                """
                CREATE TABLE IF NOT EXISTS chat_history (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    username TEXT NOT NULL,
                    question TEXT NOT NULL,
                    answer TEXT NOT NULL,
                    created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
                )
                """
            )
            # Old installs used these tables without timestamps.
            if not _column_exists(connection, "users", "created_at"):
                connection.execute("ALTER TABLE users ADD COLUMN created_at TEXT")
            if not _column_exists(connection, "chat_history", "created_at"):
                connection.execute("ALTER TABLE chat_history ADD COLUMN created_at TEXT")
            connection.execute(
                "CREATE INDEX IF NOT EXISTS idx_chat_history_user_id "
                "ON chat_history(username, id DESC)"
            )
    except sqlite3.Error as exc:
        raise DatabaseError("EduAssist could not initialize its local database.") from exc


def save_chat_exchange(username: str, question: str, answer: str) -> None:
    try:
        with database_connection() as connection:
            connection.execute(
                "INSERT INTO chat_history (username, question, answer) VALUES (?, ?, ?)",
                (username, question, answer),
            )
    except sqlite3.Error as exc:
        raise DatabaseError("Your answer was generated, but chat history could not be saved.") from exc


def get_chat_messages(username: str, limit: int = 100) -> list[dict[str, str]]:
    """Return recent saved exchanges in chronological chat-message form."""
    limit = max(1, min(int(limit), 500))
    try:
        with database_connection() as connection:
            rows = connection.execute(
                """
                SELECT question, answer FROM chat_history
                WHERE username = ? COLLATE NOCASE
                ORDER BY id DESC LIMIT ?
                """,
                (username, limit),
            ).fetchall()
    except sqlite3.Error as exc:
        raise DatabaseError("Saved chat history could not be loaded.") from exc
    messages: list[dict[str, str]] = []
    for row in reversed(rows):
        messages.extend(
            [
                {"role": "user", "content": row["question"]},
                {"role": "assistant", "content": row["answer"]},
            ]
        )
    return messages


def get_chat_exchanges(username: str, limit: int = 100) -> list[dict[str, str]]:
    limit = max(1, min(int(limit), 500))
    try:
        with database_connection() as connection:
            rows = connection.execute(
                """
                SELECT question, answer, COALESCE(created_at, '') AS created_at
                FROM chat_history WHERE username = ? COLLATE NOCASE
                ORDER BY id DESC LIMIT ?
                """,
                (username, limit),
            ).fetchall()
    except sqlite3.Error as exc:
        raise DatabaseError("Saved chat history could not be loaded.") from exc
    return [dict(row) for row in rows]


def clear_chat_history(username: str) -> None:
    try:
        with database_connection() as connection:
            connection.execute("DELETE FROM chat_history WHERE username = ? COLLATE NOCASE", (username,))
    except sqlite3.Error as exc:
        raise DatabaseError("Saved chat history could not be cleared.") from exc
