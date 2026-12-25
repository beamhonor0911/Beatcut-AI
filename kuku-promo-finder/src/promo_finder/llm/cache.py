"""Version-aware disk cache keyed on provider, model, prompt version, and inputs."""

from __future__ import annotations

import hashlib
import json
from pathlib import Path
from typing import Any


def cache_key(
    *,
    provider: str,
    model: str,
    prompt_version: str,
    temperature: float,
    system: str,
    user: str,
) -> str:
    payload = json.dumps(
        [provider, model, prompt_version, temperature, system, user],
        ensure_ascii=False,
        separators=(",", ":"),
    )
    return hashlib.sha256(payload.encode("utf-8")).hexdigest()


class DiskCache:
    """Simple JSON cache storing replies only (no screenplay prompts written by default)."""

    def __init__(self, cache_dir: Path) -> None:
        self.cache_dir = cache_dir
        self.cache_dir.mkdir(parents=True, exist_ok=True)

    def _path(self, key: str, tag: str) -> Path:
        safe_tag = "".join(ch for ch in tag if ch.isalnum() or ch in ("-", "_"))[:32]
        name = f"{safe_tag}-{key[:24]}.json" if safe_tag else f"{key[:24]}.json"
        return self.cache_dir / name

    def get(self, key: str, tag: str = "") -> dict[str, Any] | None:
        p = self._path(key, tag)
        if not p.exists():
            return None
        try:
            data = json.loads(p.read_text(encoding="utf-8"))
        except (OSError, json.JSONDecodeError):
            return None
        return data if isinstance(data, dict) else None

    def set(
        self,
        key: str,
        *,
        text: str,
        provider: str,
        model: str,
        prompt_version: str,
        tokens_in: int,
        tokens_out: int,
        tag: str = "",
    ) -> None:
        p = self._path(key, tag)
        payload = {
            "text": text,
            "provider": provider,
            "model": model,
            "prompt_version": prompt_version,
            "tokens_in": tokens_in,
            "tokens_out": tokens_out,
        }
        p.write_text(json.dumps(payload, ensure_ascii=False, indent=2), encoding="utf-8")
