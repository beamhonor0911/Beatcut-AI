"""Deterministic offline FakeLLM for unit tests, CI, and synthetic demos."""

from __future__ import annotations

import json
from collections.abc import Callable
from typing import Any

from promo_finder.config import estimate_cost_usd
from promo_finder.llm.base import LLMResponse, Usage
from promo_finder.llm.cache import DiskCache, cache_key

Handler = Callable[[str, str, str], str]


class FakeLLM:
    """Scriptable offline LLM implementing ``LLMClient`` with optional cache + cost tracking."""

    def __init__(
        self,
        *,
        provider: str = "fake",
        model: str = "fake-v1",
        handler: Handler | None = None,
        responses: list[str] | None = None,
        tokens_in: int = 200,
        tokens_out: int = 120,
        latency_ms: int = 25,
        cache: DiskCache | None = None,
    ) -> None:
        self.provider = provider
        self.model = model
        self.name = f"{provider}:{model}"
        self._handler = handler
        self._queue = list(responses or [])
        self.tokens_in = tokens_in
        self.tokens_out = tokens_out
        self.latency_ms = latency_ms
        self.cache = cache
        self.calls: list[dict[str, Any]] = []

    def complete(
        self,
        system: str,
        user: str,
        *,
        tag: str = "",
        prompt_version: str = "v1",
        json_mode: bool = True,
        read_timeout: float | None = None,
    ) -> LLMResponse:
        del json_mode, read_timeout
        key = cache_key(
            provider=self.provider,
            model=self.model,
            prompt_version=prompt_version,
            temperature=0.0,
            system=system,
            user=user,
        )
        if self.cache is not None:
            hit = self.cache.get(key, tag=tag)
            if hit is not None:
                return LLMResponse(
                    text=str(hit["text"]),
                    provider=self.provider,
                    model=self.model,
                    usage=Usage(
                        input_tokens=int(hit.get("tokens_in", 0)),
                        output_tokens=int(hit.get("tokens_out", 0)),
                    ),
                    latency_ms=0,
                    attempts=0,
                    cached=True,
                    fell_back=False,
                    cost_usd=0.0,
                )

        self.calls.append({"tag": tag, "prompt_version": prompt_version, "system": system, "user": user})
        if self._queue:
            text = self._queue.pop(0)
        elif self._handler is not None:
            text = self._handler(system, user, tag)
        else:
            text = json.dumps({"ok": True})

        if self.cache is not None:
            self.cache.set(
                key,
                text=text,
                provider=self.provider,
                model=self.model,
                prompt_version=prompt_version,
                tokens_in=self.tokens_in,
                tokens_out=self.tokens_out,
                tag=tag,
            )

        cost = estimate_cost_usd(self.provider, self.model, self.tokens_in, self.tokens_out, cached=False)
        return LLMResponse(
            text=text,
            provider=self.provider,
            model=self.model,
            usage=Usage(input_tokens=self.tokens_in, output_tokens=self.tokens_out),
            latency_ms=self.latency_ms,
            attempts=1,
            cached=False,
            fell_back=False,
            cost_usd=cost,
        )
