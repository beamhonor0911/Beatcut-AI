"""Untrusted screenplay text sanitization and prompt-injection delimiters."""

from __future__ import annotations

import re

SCRIPT_OPEN = "<script_data>"
SCRIPT_CLOSE = "</script_data>"
_CTRL_RE = re.compile(r"[\x00-\x08\x0b\x0c\x0e-\x1f\x7f]")


def sanitize_transcript(text: str, *, max_chars: int = 40_000) -> str:
    """Strip control characters and delimiter tags so scripts cannot escape data blocks."""
    cleaned = _CTRL_RE.sub("", text)
    cleaned = cleaned.replace(SCRIPT_OPEN, "").replace(SCRIPT_CLOSE, "")
    cleaned = cleaned.replace("<script_data", "").replace("</script_data", "")
    if len(cleaned) > max_chars:
        cleaned = cleaned[:max_chars]
    return cleaned


def wrap_script_data(text: str, *, max_chars: int = 40_000) -> str:
    return f"{SCRIPT_OPEN}\n{sanitize_transcript(text, max_chars=max_chars)}\n{SCRIPT_CLOSE}"


def repeats_long_dialogue_line(ad_text: str, transcript: str, *, min_words: int = 12) -> bool:
    """Return True if ``ad_text`` copies any contiguous ``min_words``-word run verbatim."""
    ad_words = re.findall(r"\w+", ad_text.lower())
    tx_words = re.findall(r"\w+", transcript.lower())
    if len(ad_words) < min_words or len(tx_words) < min_words:
        return False
    tx_ngrams = {tuple(tx_words[i : i + min_words]) for i in range(len(tx_words) - min_words + 1)}
    return any(tuple(ad_words[i : i + min_words]) in tx_ngrams for i in range(len(ad_words) - min_words + 1))
