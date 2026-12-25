"""httpx-based OpenAI-compatible LLM client with Retry-After, jitter, and cost tracking."""

from __future__ import annotations

import random
import time
from typing import Any

import httpx

from promo_finder.config import estimate_cost_usd
from promo_finder.llm.base import LLMResponse, Usage
from promo_finder.llm.cache import DiskCache, cache_key
from promo_finder.llm.ratelimit import TokenBucketLimiter

NON_RETRYABLE_STATUSES = frozenset({400, 401, 403, 404})


class ProviderError(RuntimeError):
    """Sanitized provider error that never leaks raw API keys."""

    def __init__(self, message: str, *, status_code: int | None = None, retryable: bool = True) -> None:
        super().__init__(message)
        self.status_code = status_code
        self.retryable = retryable


def _redact(text: str, secret: str) -> str:
    if secret:
        return text.replace(secret, "[REDACTED]")
    return text


def _parse_retry_after(header_val: str | None) -> float | None:
    if not header_val:
        return None
    try:
        return max(0.0, float(header_val.strip()))
    except ValueError:
        return None


def _full_jitter_backoff(attempt: int, base: float = 1.0, cap: float = 20.0) -> float:
    upper = min(cap, base * (2 ** max(0, attempt - 1)))
    return float(random.uniform(0.0, upper))  # noqa: S311


class OpenAICompatClient:
    """Client for Groq, Gemini OpenAI-compat, OpenRouter, OpenAI, and Ollama."""

    def __init__(
        self,
        *,
        provider: str,
        model: str,
        base_url: str,
        api_key: str = "",
        temperature: float = 0.2,
        max_retries: int = 4,
        connect_timeout: float = 5.0,
        read_timeout: float = 45.0,
        write_timeout: float = 10.0,
        pool_timeout: float = 5.0,
        cache: DiskCache | None = None,
        limiter: TokenBucketLimiter | None = None,
        transport: httpx.BaseTransport | None = None,
    ) -> None:
        self.provider = provider
        self.model = model
        self.name = f"{provider}:{model}"
        self.base_url = base_url.rstrip("/")
        self._api_key = api_key.strip()
        self.temperature = temperature
        self.max_retries = max(1, max_retries)
        self.default_timeout = httpx.Timeout(
            connect=connect_timeout,
            read=read_timeout,
            write=write_timeout,
            pool=pool_timeout,
        )
        self.cache = cache
        self.limiter = limiter
        self._transport = transport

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
        key = cache_key(
            provider=self.provider,
            model=self.model,
            prompt_version=prompt_version,
            temperature=self.temperature,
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

        if self.limiter is not None:
            self.limiter.acquire(est_tokens=max(100, (len(system) + len(user)) // 4))

        payload: dict[str, Any] = {
            "model": self.model,
            "temperature": self.temperature,
            "messages": [
                {"role": "system", "content": system},
                {"role": "user", "content": user},
            ],
        }
        if json_mode:
            payload["response_format"] = {"type": "json_object"}

        headers: dict[str, str] = {"Content-Type": "application/json"}
        if self._api_key:
            headers["Authorization"] = f"Bearer {self._api_key}"

        timeout = (
            httpx.Timeout(
                connect=self.default_timeout.connect,
                read=read_timeout,
                write=self.default_timeout.write,
                pool=self.default_timeout.pool,
            )
            if read_timeout is not None
            else self.default_timeout
        )

        started = time.perf_counter()
        last_err = ""
        with httpx.Client(timeout=timeout, transport=self._transport) as client:
            for attempt in range(1, self.max_retries + 1):
                try:
                    resp = client.post(
                        f"{self.base_url}/chat/completions",
                        headers=headers,
                        json=payload,
                    )
                except (httpx.TimeoutException, httpx.TransportError) as exc:
                    last_err = _redact(f"{type(exc).__name__}: {exc}", self._api_key)
                    if attempt >= self.max_retries:
                        raise ProviderError(
                            f"{self.name}: transport failure after {attempt} attempts ({last_err})",
                            retryable=True,
                        ) from exc
                    time.sleep(_full_jitter_backoff(attempt))
                    continue

                if resp.status_code == 200:
                    data = resp.json()
                    text = str(data["choices"][0]["message"]["content"])
                    usage_raw = data.get("usage") or {}
                    tok_in = int(usage_raw.get("prompt_tokens", 0))
                    tok_out = int(usage_raw.get("completion_tokens", 0))
                    latency_ms = int((time.perf_counter() - started) * 1000)
                    cost = estimate_cost_usd(
                        self.provider,
                        self.model,
                        tok_in,
                        tok_out,
                        cached=False,
                    )
                    if self.cache is not None:
                        self.cache.set(
                            key,
                            text=text,
                            provider=self.provider,
                            model=self.model,
                            prompt_version=prompt_version,
                            tokens_in=tok_in,
                            tokens_out=tok_out,
                            tag=tag,
                        )
                    return LLMResponse(
                        text=text,
                        provider=self.provider,
                        model=self.model,
                        usage=Usage(input_tokens=tok_in, output_tokens=tok_out),
                        latency_ms=latency_ms,
                        attempts=attempt,
                        cached=False,
                        fell_back=False,
                        cost_usd=cost,
                    )

                snippet = _redact(resp.text[:200], self._api_key)
                if resp.status_code in NON_RETRYABLE_STATUSES:
                    raise ProviderError(
                        f"{self.name}: HTTP {resp.status_code} ({snippet})",
                        status_code=resp.status_code,
                        retryable=False,
                    )

                if resp.status_code == 429 or resp.status_code >= 500:
                    last_err = f"HTTP {resp.status_code} ({snippet})"
                    if attempt >= self.max_retries:
                        raise ProviderError(
                            f"{self.name}: exhausted {attempt} retries ({last_err})",
                            status_code=resp.status_code,
                            retryable=True,
                        )
                    retry_after = _parse_retry_after(resp.headers.get("Retry-After"))
                    wait = retry_after if retry_after is not None else _full_jitter_backoff(attempt)
                    time.sleep(wait)
                    continue

                raise ProviderError(
                    f"{self.name}: unexpected HTTP {resp.status_code} ({snippet})",
                    status_code=resp.status_code,
                    retryable=False,
                )

        raise ProviderError(f"{self.name}: failed ({last_err})", retryable=True)
