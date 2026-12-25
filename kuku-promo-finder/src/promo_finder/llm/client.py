"""
The ONLY place that talks to a model. To swap models, change the preset name
(CLI: --model groq) or add a preset below. Nothing else in the code changes.

Most providers speak the OpenAI chat format, so one HTTP call covers
Gemini, Groq, OpenRouter, OpenAI and a local Ollama. Anthropic has its own format.
Check each provider's site for current model names; they change often.
"""

import hashlib
import json
import os
import re
import time
from pathlib import Path

import requests

PRESETS = {
    # name: (style, base_url, model, env var holding the key)
    "gemini": (
        "openai",
        "https://generativelanguage.googleapis.com/v1beta/openai",
        "gemini-3.8-flash",
        "GEMINI_API_KEY",
    ),
    "groq": ("openai", "https://api.groq.com/openai/v1", "openai/gpt-oss-120b", "GROQ_API_KEY"),
    "openrouter": (
        "openai",
        "https://openrouter.ai/api/v1",
        "meta-llama/llama-3.3-70b-instruct:free",
        "OPENROUTER_API_KEY",
    ),
    "openai": ("openai", "https://api.openai.com/v1", "gpt-4o-mini", "OPENAI_API_KEY"),
    "ollama": ("openai", "http://localhost:11434/v1", "llama3.1", ""),
    "anthropic": ("anthropic", "https://api.anthropic.com/v1", "claude-sonnet-4-5", "ANTHROPIC_API_KEY"),
    # Any OpenAI-compatible API (e.g. one Kuku provides): give the base URL and model name at run time
    "custom": ("openai", "", "", "CUSTOM_API_KEY"),
}

CACHE_DIR = Path(os.environ.get("PROMO_CACHE", ".llm_cache"))


class CacheMiss(RuntimeError):
    """Raised in cache-only mode when a reply was never saved."""


class LLM:
    def __init__(
        self,
        preset="gemini",
        model=None,
        temperature=0.2,
        min_interval=4.0,
        api_key=None,
        cache_only=False,
        cache_dir=None,
        base_url=None,
    ):
        style, default_url, default_model, key_env = PRESETS[preset]
        url = (
            (base_url or (os.environ.get("CUSTOM_BASE_URL", "") if preset == "custom" else "") or default_url)
            .strip()
            .rstrip("/")
        )
        for suffix in ("/chat/completions", "/messages"):  # tolerate a pasted full endpoint URL
            if url.endswith(suffix):
                url = url[: -len(suffix)]
        self.preset, self.style, self.base_url = preset, style, url.rstrip("/")
        self.model = (model or os.environ.get("LLM_MODEL") or default_model).strip()
        if not self.base_url or not self.model:
            raise RuntimeError(
                "A custom model needs a base URL (e.g. https://api.example.com/v1) and a model name."
            )
        # strip() removes stray spaces/newlines from copy-pasted keys
        self.key = (
            (api_key or (os.environ.get(key_env, "") if key_env else ""))
            .strip()
            .strip('"')
            .strip("'")
            .strip()
        )
        self.cache_only = cache_only
        if key_env and not self.key and not cache_only:
            raise RuntimeError(f"Set {key_env} (or pass --model rules to run without a model).")
        self.temperature = temperature
        self.min_interval = min_interval  # seconds between calls (free-tier rate limits)
        self._last = 0.0
        self.stats = {"calls": 0, "cache_hits": 0, "in_tokens": 0, "out_tokens": 0}
        self.cache_dir = Path(cache_dir) if cache_dir else CACHE_DIR
        self.cache_dir.mkdir(parents=True, exist_ok=True)

    @property
    def name(self):
        return f"{self.preset}:{self.model}"

    # ---------- public ----------
    def json(self, system: str, user: str, tag: str = "") -> dict:
        """Ask for JSON; retry once with the parse error if the model breaks format."""
        raw = self.text(system, user, tag)
        try:
            return extract_json(raw)
        except ValueError as e:
            fix = user + f"\n\nYour previous reply was not valid JSON ({e}). Reply with ONLY the JSON object."
            return extract_json(self.text(system, fix, tag + "-retry"))

    def text(self, system: str, user: str, tag: str = "") -> str:
        key = hashlib.sha256(json.dumps([self.name, self.temperature, system, user]).encode()).hexdigest()[
            :24
        ]
        path = self.cache_dir / (f"{tag}-{key}.json" if tag else f"{key}.json")
        if path.exists():
            self.stats["cache_hits"] += 1
            return json.loads(path.read_text(encoding="utf-8"))["response"]
        if self.cache_only:
            raise CacheMiss(f"not in cache ({tag or 'untagged'})")
        reply = self._call_with_retries(system, user)
        path.write_text(
            json.dumps({"model": self.name, "system": system, "user": user, "response": reply}, indent=1),
            encoding="utf-8",
        )
        return reply

    # ---------- internals ----------
    def _redact(self, msg: str) -> str:
        """Never let the API key appear in an error message or log."""
        msg = str(msg)
        if self.key:
            for form in (self.key, repr(self.key)[1:-1]):
                msg = msg.replace(form, "***")
        # belt and braces: blank anything that looks like an auth header value or a key param
        msg = re.sub(r"(Bearer\s+)[^'\"\s]+(\\n[^'\"\s]*)?", r"\1***", msg)
        msg = re.sub(r"(key=)[^&\s'\"]+", r"\1***", msg)
        return msg

    def _call_with_retries(self, system, user, tries=5):
        try:
            return self._call_with_retries_inner(system, user, tries)
        except Exception as e:
            raise RuntimeError(self._redact(f"{type(e).__name__}: {e}")) from None

    def _call_with_retries_inner(self, system, user, tries=5):
        for attempt in range(tries):
            wait = self.min_interval - (time.time() - self._last)
            if wait > 0:
                time.sleep(wait)
            self._last = time.time()
            try:
                return self._call(system, user)
            except (requests.Timeout, requests.ConnectionError) as e:
                # network hiccup or slow model: wait and retry (2s, 4s, 8s, 16s)
                if attempt < tries - 1:
                    time.sleep(2 ** (attempt + 1))
                    continue
                raise RuntimeError(
                    f"{self.name}: no response after {tries} tries ({type(e).__name__})"
                ) from e
            except requests.HTTPError as e:
                code = e.response.status_code if e.response is not None else 0
                if code in (429, 500, 502, 503, 529) and attempt < tries - 1:
                    time.sleep(min(60, 8 * (attempt + 1)))  # back off and retry
                    continue
                body = e.response.text[:300] if e.response is not None else ""
                raise RuntimeError(f"{self.name} HTTP {code}: {body}") from e
        raise RuntimeError("unreachable")

    def _call(self, system, user):
        self.stats["calls"] += 1
        if self.style == "anthropic":
            r = requests.post(
                f"{self.base_url}/messages",
                timeout=180,
                headers={
                    "x-api-key": self.key,
                    "anthropic-version": "2023-06-01",
                    "content-type": "application/json",
                },
                json={
                    "model": self.model,
                    "max_tokens": 4000,
                    "temperature": self.temperature,
                    "system": system,
                    "messages": [{"role": "user", "content": user}],
                },
            )
            r.raise_for_status()
            d = r.json()
            u = d.get("usage", {})
            self.stats["in_tokens"] += u.get("input_tokens", 0)
            self.stats["out_tokens"] += u.get("output_tokens", 0)
            return "".join(c.get("text", "") for c in d["content"])
        headers = {"content-type": "application/json"}
        if self.key:
            headers["authorization"] = f"Bearer {self.key}"
        r = requests.post(
            f"{self.base_url}/chat/completions",
            timeout=180,
            headers=headers,
            json={
                "model": self.model,
                "temperature": self.temperature,
                "messages": [{"role": "system", "content": system}, {"role": "user", "content": user}],
            },
        )
        r.raise_for_status()
        d = r.json()
        u = d.get("usage") or {}
        self.stats["in_tokens"] += u.get("prompt_tokens", 0)
        self.stats["out_tokens"] += u.get("completion_tokens", 0)
        return d["choices"][0]["message"]["content"]


def extract_json(raw: str) -> dict:
    """Pull the first JSON object out of a reply, tolerating ```json fences and chatter."""
    s = re.sub(r"```(?:json)?", "", raw or "").strip()
    start = s.find("{")
    if start < 0:
        raise ValueError("no '{' found")
    depth, in_str, esc = 0, False, False
    for i, ch in enumerate(s[start:], start):
        if in_str:
            if esc:
                esc = False
            elif ch == "\\":
                esc = True
            elif ch == '"':
                in_str = False
            continue
        if ch == '"':
            in_str = True
        elif ch == "{":
            depth += 1
        elif ch == "}":
            depth -= 1
            if depth == 0:
                return json.loads(s[start : i + 1])
    raise ValueError("unbalanced braces")
