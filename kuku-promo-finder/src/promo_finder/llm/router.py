"""Ordered multi-provider fallback router with per-entry circuit breaker."""

from __future__ import annotations

import time
from collections.abc import Sequence

from promo_finder.llm.base import LLMClient, LLMResponse, StructuredOutputError


class AllProvidersFailedError(RuntimeError):
    """Raised when every provider in the router chain fails or is circuit-open."""


class _CircuitBreaker:
    def __init__(self, threshold: int = 3, open_seconds: float = 60.0) -> None:
        self.threshold = threshold
        self.open_seconds = open_seconds
        self.failures = 0
        self.open_until = 0.0

    def is_open(self) -> bool:
        return time.monotonic() < self.open_until

    def record_success(self) -> None:
        self.failures = 0
        self.open_until = 0.0

    def record_failure(self) -> None:
        self.failures += 1
        if self.failures >= self.threshold:
            self.open_until = time.monotonic() + self.open_seconds


class LLMRouter:
    """Tries clients in order; skips open circuits; never falls back on schema errors."""

    def __init__(
        self,
        clients: Sequence[LLMClient],
        *,
        failure_threshold: int = 3,
        open_seconds: float = 60.0,
    ) -> None:
        if not clients:
            raise ValueError("LLMRouter requires at least one client")
        self.clients = list(clients)
        self.name = "router:" + "->".join(c.name for c in self.clients)
        self._breakers = {
            i: _CircuitBreaker(threshold=failure_threshold, open_seconds=open_seconds)
            for i in range(len(self.clients))
        }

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
        errors: list[str] = []
        total_attempts = 0
        for idx, client in enumerate(self.clients):
            cb = self._breakers[idx]
            if cb.is_open():
                errors.append(f"{client.name}: circuit open")
                continue
            try:
                resp = client.complete(
                    system,
                    user,
                    tag=tag,
                    prompt_version=prompt_version,
                    json_mode=json_mode,
                    read_timeout=read_timeout,
                )
                cb.record_success()
                total_attempts += resp.attempts
                return resp.model_copy(
                    update={
                        "fell_back": idx > 0 or resp.fell_back,
                        "attempts": max(total_attempts, resp.attempts),
                    }
                )
            except StructuredOutputError:
                raise
            except Exception as exc:
                cb.record_failure()
                errors.append(f"{client.name}: {exc}")
        raise AllProvidersFailedError("All providers failed: " + "; ".join(errors))
