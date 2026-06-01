"""Input validation utilities."""

from __future__ import annotations

import re
from typing import Optional


def validate_query(query: str, max_length: int = 2000) -> tuple[bool, Optional[str]]:
    """Validate a user query.

    Args:
        query: The query string to validate.
        max_length: Maximum allowed length.

    Returns:
        Tuple of (is_valid, error_message).
    """
    if not query or not query.strip():
        return False, "Query cannot be empty"

    if len(query) > max_length:
        return False, f"Query exceeds {max_length} characters"

    return True, None


def validate_filename(filename: str) -> tuple[bool, Optional[str]]:
    """Validate an uploaded filename.

    Args:
        filename: The filename to validate.

    Returns:
        Tuple of (is_valid, error_message).
    """
    if not filename:
        return False, "Filename cannot be empty"

    if not filename.lower().endswith(".pdf"):
        return False, "Only PDF files are supported"

    if len(filename) > 255:
        return False, "Filename too long"

    dangerous_pattern = r'[<>:"/\\|?*\x00-\x1f]'
    if re.search(dangerous_pattern, filename):
        return False, "Filename contains invalid characters"

    return True, None


def sanitize_text(text: str) -> str:
    """Remove potentially dangerous content from text.

    Args:
        text: Input text to sanitize.

    Returns:
        Sanitized text.
    """
    text = text.strip()
    text = re.sub(r'[\x00-\x08\x0b\x0c\x0e-\x1f\x7f]', '', text)
    return text
