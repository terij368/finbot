"""Normalize extracted text without removing useful financial notation."""

import re


def clean_text(text: str) -> str:
    """Normalize whitespace while retaining punctuation, numbers, and line breaks."""
    text = text.replace("\x00", "")
    text = re.sub(r"[ \t]+", " ", text)
    text = re.sub(r"\n{3,}", "\n\n", text)
    return text.strip()
