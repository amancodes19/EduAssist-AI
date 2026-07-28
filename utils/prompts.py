"""Notes-generation feature."""

from __future__ import annotations

from utils.ai import text_request


def generate_notes(topic: str) -> str:
    topic = topic.strip()
    if not topic:
        raise ValueError("Please enter a topic.")
    return text_request(
        "Create easy-to-study notes about the following topic. Use Markdown headings, "
        "short bullet points, a brief example where helpful, and simple English.\n\n"
        f"Topic: {topic[:500]}",
        max_tokens=1_500,
    )
