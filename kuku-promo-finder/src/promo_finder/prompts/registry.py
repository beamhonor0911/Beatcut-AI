"""Load versioned prompt templates from markdown files."""

from __future__ import annotations

from dataclasses import dataclass
from functools import lru_cache
from pathlib import Path

_TEMPLATES_DIR = Path(__file__).with_name("templates")


@dataclass(frozen=True)
class PromptTemplate:
    name: str
    version: str
    body: str


@lru_cache(maxsize=32)
def load_prompt(name: str) -> PromptTemplate:
    path = _TEMPLATES_DIR / f"{name}.md"
    raw = path.read_text(encoding="utf-8").replace("\r\n", "\n")
    version = "v1"
    body = raw.strip()
    if raw.startswith("---\n"):
        parts = raw.split("---\n", 2)
        if len(parts) == 3:
            header, rest = parts[1], parts[2]
            for line in header.splitlines():
                if line.lower().startswith("version:"):
                    version = line.split(":", 1)[1].strip()
            body = rest.strip()
    return PromptTemplate(name=name, version=version, body=body)
