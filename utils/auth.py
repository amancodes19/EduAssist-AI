"""Authentication helpers backed by bcrypt and SQLite."""

from __future__ import annotations

import re
import sqlite3

import bcrypt

from utils.database import DatabaseError, create_database, database_connection


USERNAME_PATTERN = re.compile(r"^[A-Za-z0-9_.-]{3,32}$")
MIN_PASSWORD_LENGTH = 8


def normalize_username(username: str) -> str:
    return username.strip()


def validate_registration(username: str, password: str) -> str | None:
    username = normalize_username(username)
    if not USERNAME_PATTERN.fullmatch(username):
        return "Username must be 3–32 characters using letters, numbers, dots, hyphens, or underscores."
    if len(password) < MIN_PASSWORD_LENGTH:
        return f"Password must contain at least {MIN_PASSWORD_LENGTH} characters."
    if len(password) > 256:
        return "Password is too long."
    return None


def register_user(username: str, password: str) -> bool:
    """Register a user and return False only when that username already exists."""
    username = normalize_username(username)
    validation_error = validate_registration(username, password)
    if validation_error:
        raise ValueError(validation_error)

    password_hash = bcrypt.hashpw(password.encode("utf-8"), bcrypt.gensalt())
    try:
        create_database()
        with database_connection() as connection:
            # Prevent concurrent sign-ups with usernames differing only by case.
            connection.execute("BEGIN IMMEDIATE")
            existing = connection.execute(
                "SELECT 1 FROM users WHERE username = ? COLLATE NOCASE", (username,)
            ).fetchone()
            if existing:
                return False
            connection.execute(
                "INSERT INTO users (username, password) VALUES (?, ?)", (username, password_hash)
            )
            return True
    except sqlite3.IntegrityError:
        return False
    except DatabaseError:
        raise
    except sqlite3.Error as exc:
        raise DatabaseError("Your account could not be created right now.") from exc


def authenticate_user(username: str, password: str) -> str | None:
    """Return the canonical stored username on success, otherwise None."""
    username = normalize_username(username)
    if not username or not password:
        return None
    try:
        create_database()
        with database_connection() as connection:
            row = connection.execute(
                "SELECT username, password FROM users WHERE username = ? COLLATE NOCASE", (username,)
            ).fetchone()
    except DatabaseError:
        raise
    except sqlite3.Error as exc:
        raise DatabaseError("Login is temporarily unavailable.") from exc
    if not row:
        return None

    stored_hash = row["password"]
    if isinstance(stored_hash, str):
        stored_hash = stored_hash.encode("utf-8")
    try:
        return str(row["username"]) if bcrypt.checkpw(password.encode("utf-8"), stored_hash) else None
    except (TypeError, ValueError):
        # A malformed legacy record must not crash the login page.
        return None


def login_user(username: str, password: str) -> bool:
    """Backward-compatible boolean login helper."""
    return authenticate_user(username, password) is not None
