"""Central configuration for EduAssist AI.

Settings are read from Streamlit secrets first (for Streamlit Cloud) and then
from environment variables / a local .env file (for local development).
"""

from __future__ import annotations

import os
from pathlib import Path
from typing import Final

from dotenv import load_dotenv


APP_DIR: Final[Path] = Path(__file__).resolve().parent
load_dotenv(APP_DIR / ".env", override=False)

DEFAULT_MODEL: Final[str] = "llama-3.3-70b-versatile"
GROQ_MODEL: Final[str] = os.getenv("GROQ_MODEL", DEFAULT_MODEL)
MAX_PDF_UPLOAD_BYTES: Final[int] = 10 * 1024 * 1024
MAX_PDF_TEXT_CHARS: Final[int] = 40_000


def get_secret(name: str) -> str | None:
    """Return a configuration value without requiring Streamlit at test time."""
    try:
        import streamlit as st

        value = st.secrets.get(name)
        if value:
            return str(value)
    except Exception:
        # A missing secrets.toml is normal when the app runs locally.
        pass

    value = os.getenv(name)
    return value.strip() if value else None


def get_database_path() -> Path:
    """Return a writable database path on Windows, Linux, and Streamlit Cloud.

    Streamlit Cloud's local disk is ephemeral, but it is writable for the life
    of an app instance. Set EDUASSIST_DB_PATH when a persistent mounted volume
    or another writable location is available.
    """
    configured_path = get_secret("EDUASSIST_DB_PATH")
    if configured_path:
        return Path(configured_path).expanduser()
    return APP_DIR / "database" / "student.db"
