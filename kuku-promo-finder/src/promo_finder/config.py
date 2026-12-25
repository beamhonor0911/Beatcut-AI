"""Application settings, model registry, limits, and pricing table."""

from __future__ import annotations

from functools import lru_cache

from pydantic import Field, SecretStr
from pydantic_settings import BaseSettings, SettingsConfigDict

# Provider pricing in USD per 1M tokens: (input_per_1m, output_per_1m).
# Per blueprint rule: do not guess prices — populate from each provider's live pricing page
# and record the URL + date checked before quoting dollar figures in production reports.
PRICES: dict[str, tuple[float, float]] = {
    # e.g. "groq:openai/gpt-oss-120b": (0.0, 0.0),  # https://groq.com/pricing (set before prod)
    # e.g. "gemini:gemini-2.5-flash": (0.0, 0.0),   # https://ai.google.dev/pricing (set before prod)
}

DEFAULT_MODEL_CHAIN: tuple[str, ...] = (
    "groq:openai/gpt-oss-120b",
    "groq:llama-3.1-8b-instant",
    "gemini:gemini-2.5-flash",
)

PROVIDER_URLS: dict[str, str] = {
    "groq": "https://api.groq.com/openai/v1",
    "gemini": "https://generativelanguage.googleapis.com/v1beta/openai",
    "openrouter": "https://openrouter.ai/api/v1",
    "openai": "https://api.openai.com/v1",
    "ollama": "http://localhost:11434/v1",
}

ALLOWED_UPLOAD_EXTENSIONS: frozenset[str] = frozenset({".txt", ".md", ".json", ".csv"})


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", env_file_encoding="utf-8", extra="ignore")

    groq_api_key: SecretStr = SecretStr("")
    gemini_api_key: SecretStr = SecretStr("")
    openai_api_key: SecretStr = SecretStr("")
    anthropic_api_key: SecretStr = SecretStr("")
    openrouter_api_key: SecretStr = SecretStr("")
    app_password: SecretStr = SecretStr("")

    model_chain: tuple[str, ...] = DEFAULT_MODEL_CHAIN
    daily_token_budget: int = Field(default=300_000, ge=1)
    max_runs_per_session: int = Field(default=5, ge=1)
    max_episodes_per_run: int = Field(default=10, ge=1)

    max_zip_entries: int = Field(default=200, ge=1)
    max_zip_uncompressed_bytes: int = Field(default=25 * 1024 * 1024, ge=1)
    max_episode_chars: int = Field(default=40_000, ge=100)

    connect_timeout_s: float = Field(default=5.0, gt=0)
    read_timeout_s: float = Field(default=45.0, gt=0)
    write_timeout_s: float = Field(default=10.0, gt=0)
    pool_timeout_s: float = Field(default=5.0, gt=0)
    max_retries: int = Field(default=4, ge=1)
    provider_rpm: int = Field(default=30, ge=1)
    provider_tpm: int = Field(default=60_000, ge=1)

    log_prompts: bool = False

    def api_key_for(self, provider: str) -> str:
        mapping = {
            "groq": self.groq_api_key,
            "gemini": self.gemini_api_key,
            "openai": self.openai_api_key,
            "anthropic": self.anthropic_api_key,
            "openrouter": self.openrouter_api_key,
        }
        secret = mapping.get(provider)
        return secret.get_secret_value().strip() if secret is not None else ""


@lru_cache(maxsize=1)
def get_settings() -> Settings:
    return Settings()


def estimate_cost_usd(provider: str, model: str, tokens_in: int, tokens_out: int, *, cached: bool) -> float:
    if cached:
        return 0.0
    key = f"{provider}:{model}"
    rates = PRICES.get(key)
    if rates is None:
        return 0.0
    in_per_m, out_per_m = rates
    return round((tokens_in * in_per_m + tokens_out * out_per_m) / 1_000_000.0, 8)
