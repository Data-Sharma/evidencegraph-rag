from __future__ import annotations

import re
import unicodedata

TOKEN_RE = re.compile(r"[a-z0-9][a-z0-9_-]*", re.IGNORECASE)


def normalize(text: str) -> str:
    return " ".join(unicodedata.normalize("NFKC", text).lower().split())


def tokenize(text: str) -> list[str]:
    return TOKEN_RE.findall(normalize(text))


def chunk_text(text: str, size: int = 900, overlap: int = 120) -> list[str]:
    if size <= overlap or size < 1:
        raise ValueError("size must be greater than overlap and positive")
    words = text.split()
    if not words:
        return []
    chunks: list[str] = []
    start = 0
    while start < len(words):
        end = min(len(words), start + size)
        chunks.append(" ".join(words[start:end]))
        if end == len(words):
            break
        start = end - overlap
    return chunks
