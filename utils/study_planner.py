"""Study-planner feature."""

from __future__ import annotations

from utils.ai import text_request


def generate_study_plan(subject: str, goal: str, days_remaining: int, daily_hours: float) -> str:
    subject = subject.strip()
    goal = goal.strip()
    if not subject:
        raise ValueError("Please enter a subject or exam.")
    if not goal:
        raise ValueError("Please describe what you need to cover.")
    if days_remaining < 0:
        raise ValueError("Choose an exam date that is today or later.")
    if daily_hours <= 0:
        raise ValueError("Daily study time must be greater than zero.")
    return text_request(
        "Create a realistic student-friendly study plan in Markdown. Include a daily schedule, "
        "topic priorities, short revision blocks, practice recommendations, and a final-day checklist.\n\n"
        f"Subject/exam: {subject[:300]}\n"
        f"Coverage goal: {goal[:1_500]}\n"
        f"Days remaining: {days_remaining}\n"
        f"Available study time per day: {daily_hours:g} hours",
        max_tokens=1_600,
    )
