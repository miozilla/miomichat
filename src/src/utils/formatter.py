"""Response formatting utilities for Miomichat."""

import re
import unicodedata
from typing import Optional


def format_single_line(text: Optional[str]) -> str:
    """Format AI response text to ensure it appears as exactly one single line.

    Replaces newlines and carriage returns with spaces, collapses consecutive
    whitespace, removes unwanted control characters, and strips leading/trailing
    whitespace while preserving readable punctuation and Unicode characters.

    Args:
        text: Raw response string from the AI service.

    Returns:
        A single-line sanitized string.
    """
    if text is None:
        return ""

    if not isinstance(text, str):
        text = str(text)

    # Replace newlines and carriage returns with spaces
    cleaned = text.replace("\r", " ").replace("\n", " ")

    # Remove unwanted control characters (ASCII 0-31 and 127, except space)
    # Also strip unicode Cc (other, control) category characters
    cleaned = "".join(
        ch for ch in cleaned
        if not (unicodedata.category(ch) == "Cc")
    )

    # Collapse consecutive whitespace characters into a single space
    cleaned = re.sub(r"\s+", " ", cleaned)

    # Strip leading and trailing whitespace
    return cleaned.strip()
