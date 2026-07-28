"""Shared, defensive Groq client and completion helpers."""

from __future__ import annotations

import logging
from functools import lru_cache
from typing import Sequence

from groq import Groq

from config import GROQ_MODEL, get_secret


LOGGER = logging.getLogger(__name__)


class AIServiceError(RuntimeError):
    """A user-safe explanation for a Groq service failure."""


@lru_cache(maxsize=1)
def _client_for(api_key: str) -> Groq:
    return Groq(api_key=api_key, timeout=30.0, max_retries=2)


def get_groq_client() -> Groq:
    api_key = get_secret("GROQ_API_KEY")
    if not api_key:
        raise AIServiceError(
            "Groq is not configured. Add GROQ_API_KEY to .env locally or Streamlit secrets when deployed."
        )
    return _client_for(api_key)


def _friendly_error(error: Exception) -> str:
    error_name = type(error).__name__.lower()
    if "rate" in error_name or "limit" in error_name:
        return "Groq's request limit was reached. Please wait a moment and try again."
    if "authentication" in error_name or "permission" in error_name:
        return "Groq rejected the configured API key or model permission. Check your deployment secret."
    if "connection" in error_name or "timeout" in error_name:
        return "EduAssist could not reach Groq. Check your connection and try again."
    return "The AI service could not complete that request. Please try again shortly."


def generate_completion(
    messages: Sequence[dict[str, str]], *, temperature: float = 0.4, max_tokens: int = 1_200
) -> str:
    """Call Groq once and return non-empty text without exposing API internals."""
    try:
        response = get_groq_client().chat.completions.create(
            model=GROQ_MODEL,
            messages=list(messages),
            temperature=temperature,
            max_tokens=max_tokens,
        )
        content = response.choices[0].message.content if response.choices else None
        if not content or not content.strip():
            raise AIServiceError("The AI service returned an empty response. Please try again.")
        return content.strip()
    except AIServiceError:
        raise
    except Exception as exc:
        LOGGER.exception("Groq completion failed")
        raise AIServiceError(_friendly_error(exc)) from exc


def text_request(instruction: str, *, max_tokens: int = 1_200) -> str:
    return generate_completion(
        [
            {
                "role": "system",
                "content": "You are EduAssist, a clear, supportive AI tutor. Be accurate and concise.",
            },
            {"role": "user", "content": instruction},
        ],
        max_tokens=max_tokens,
    )
