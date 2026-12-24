from __future__ import annotations

import re
import unicodedata


TELUGU_CHARACTER = re.compile(r"[\u0c00-\u0c7f]")
WHITESPACE = re.compile(r"\s+")


def normalize_telugu_text(text: str, max_characters: int = 5000) -> str:
    normalized = WHITESPACE.sub(" ", unicodedata.normalize("NFC", text)).strip()
    if not normalized:
        raise ValueError("text must not be empty")
    if len(normalized) > max_characters:
        raise ValueError(f"text exceeds {max_characters} characters")
    if not TELUGU_CHARACTER.search(normalized):
        raise ValueError("text must contain Telugu characters")
    return normalized
