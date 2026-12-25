import time
from pathlib import Path

import httpx
import pytest
import respx

from promo_finder.llm.cache import DiskCache
from promo_finder.llm.fake import FakeLLM
from promo_finder.llm.openai_compat import OpenAICompatClient, ProviderError
from promo_finder.llm.router import AllProvidersFailedError, LLMRouter


def _ok_json(text: str = '{"ok": true}') -> httpx.Response:
    return httpx.Response(
        200,
        json={
            "choices": [{"message": {"content": text}}],
            "usage": {"prompt_tokens": 100, "completion_tokens": 50},
        },
    )


@respx.mock
def test_retry_after_honored_on_429(monkeypatch: pytest.MonkeyPatch) -> None:
    slept: list[float] = []
    monkeypatch.setattr(time, "sleep", lambda s: slept.append(s))
    route = respx.post("https://api.groq.com/openai/v1/chat/completions").mock(
        side_effect=[
            httpx.Response(429, headers={"Retry-After": "2"}, text="rate limited"),
            _ok_json(),
        ]
    )
    client = OpenAICompatClient(
        provider="groq",
        model="m1",
        base_url="https://api.groq.com/openai/v1",
        api_key="sk-secret-key",
    )
    resp = client.complete("sys", "usr")
    assert route.call_count == 2
    assert slept and slept[0] >= 2.0
    assert resp.attempts == 2


@respx.mock
def test_five_503s_then_fallback_to_gemini(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setattr(time, "sleep", lambda _s: None)
    respx.post("https://api.groq.com/openai/v1/chat/completions").mock(
        return_value=httpx.Response(503, text="down")
    )
    respx.post("https://generativelanguage.googleapis.com/v1beta/openai/chat/completions").mock(
        return_value=_ok_json('{"from": "gemini"}')
    )
    groq = OpenAICompatClient(
        provider="groq", model="m1", base_url="https://api.groq.com/openai/v1", api_key="k1", max_retries=4
    )
    gemini = OpenAICompatClient(
        provider="gemini",
        model="g1",
        base_url="https://generativelanguage.googleapis.com/v1beta/openai",
        api_key="k2",
    )
    router = LLMRouter([groq, gemini])
    resp = router.complete("sys", "usr")
    assert resp.provider == "gemini"
    assert resp.fell_back is True


@respx.mock
def test_401_no_retry_and_key_redacted(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setattr(time, "sleep", lambda _s: None)
    fake_key = "gsk_TEST_PLACEHOLDER_12345"
    route = respx.post("https://api.groq.com/openai/v1/chat/completions").mock(
        return_value=httpx.Response(401, text=f"bad key {fake_key}")
    )
    client = OpenAICompatClient(
        provider="groq", model="m1", base_url="https://api.groq.com/openai/v1", api_key=fake_key
    )
    with pytest.raises(ProviderError) as exc_info:
        client.complete("sys", "usr")
    assert route.call_count == 1
    assert fake_key not in str(exc_info.value)


@respx.mock
def test_all_providers_down_raises() -> None:
    respx.post("https://api.groq.com/openai/v1/chat/completions").mock(
        return_value=httpx.Response(401, text="nope")
    )
    c1 = OpenAICompatClient(
        provider="groq", model="m1", base_url="https://api.groq.com/openai/v1", api_key="k"
    )
    router = LLMRouter([c1])
    with pytest.raises(AllProvidersFailedError):
        router.complete("sys", "usr")


def test_disk_cache_hit_costs_zero(tmp_path: Path) -> None:
    cache = DiskCache(tmp_path / "cache")
    fake = FakeLLM(cache=cache, tokens_in=500, tokens_out=250)
    r1 = fake.complete("sys", "usr", prompt_version="v1")
    r2 = fake.complete("sys", "usr", prompt_version="v1")
    assert r1.cached is False
    assert r2.cached is True
    assert r2.cost_usd == 0.0
    assert len(fake.calls) == 1
    # Changing prompt_version invalidates cache
    r3 = fake.complete("sys", "usr", prompt_version="v2")
    assert r3.cached is False
    assert len(fake.calls) == 2
