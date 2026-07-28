"""Quiz-generation feature."""

from __future__ import annotations

from utils.ai import text_request


def generate_quiz(topic: str) -> str:
    topic = topic.strip()
    if not topic:
        raise ValueError("Please enter a quiz topic.")
    return text_request(
        "Create exactly five multiple-choice questions about the topic below. Number each "
        "question, provide options A–D, then include a separate answer key with brief "
        "explanations. Use Markdown.\n\n"
        f"Topic: {topic[:500]}",
        max_tokens=1_500,
    )
