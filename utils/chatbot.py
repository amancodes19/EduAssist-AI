"""Conversational AI feature."""

from __future__ import annotations

from typing import Iterable

from utils.ai import generate_completion


SYSTEM_PROMPT = (
    "You are EduAssist, a helpful study-support assistant. Explain concepts in clear, "
    "student-friendly language. State uncertainty instead of inventing facts."
)


def ask_ai(question: str, history: Iterable[dict[str, str]] | None = None) -> str:
    question = question.strip()
    if not question:
        raise ValueError("Please enter a question.")
    messages: list[dict[str, str]] = [{"role": "system", "content": SYSTEM_PROMPT}]
    if history:
        valid_history = [
            {"role": item["role"], "content": item["content"].strip()[:4_000]}
            for item in history
            if item.get("role") in {"user", "assistant"} and item.get("content", "").strip()
        ]
        messages.extend(valid_history[-12:])
    messages.append({"role": "user", "content": question[:8_000]})
    return generate_completion(messages, temperature=0.5, max_tokens=1_000)
