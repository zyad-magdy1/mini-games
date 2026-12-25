"""Input validation shared by forms and persistence operations."""

import re


EMAIL_PATTERN = re.compile(r"^[^@\s]+@[^@\s]+\.[^@\s]+$")


def validate_username(username: str) -> str:
    cleaned = username.strip()
    if not 3 <= len(cleaned) <= 20:
        raise ValueError("Username must be between 3 and 20 characters.")
    if not cleaned.replace("_", "").replace("-", "").isalnum():
        raise ValueError("Username may contain letters, numbers, underscores, and hyphens.")
    return cleaned


def validate_email(email: str) -> str:
    cleaned = email.strip()
    if not EMAIL_PATTERN.fullmatch(cleaned):
        raise ValueError("Enter a valid email address, or leave the field empty.")
    return cleaned
