"""LLM client protocol, response models, and schema-validated completion helper."""

from __future__ import annotations

import json
from typing import Protocol, TypeVar

from pydantic import BaseModel, ValidationError

from .client import extract_json

T = TypeVar("T", bound=BaseModel)


class Usage(BaseModel):
    input_tokens: int = 0
    output_tokens: int = 0


class LLMResponse(BaseModel):
    text: str
    provider: str
    model: str
    usage: Usage = Usage()
    latency_ms: int = 0
    attempts: int = 1
    cached: bool = False
    fell_back: bool = False
    cost_usd: float = 0.0


class StructuredOutputError(RuntimeError):
    """Raised when an LLM reply fails Pydantic validation twice (initial + repair)."""

    def __init__(self, message: str, raw_reply: str, errors: str = "") -> None:
        super().__init__(message)
        self.raw_reply = raw_reply
        self.errors = errors


class LLMClient(Protocol):
    name: str

    def complete(
        self,
        system: str,
        user: str,
        *,
        tag: str = "",
        prompt_version: str = "v1",
        json_mode: bool = True,
        read_timeout: float | None = None,
    ) -> LLMResponse: ...


def complete_structured(
    client: LLMClient,
    schema: type[T],
    system: str,
    user: str,
    *,
    tag: str = "",
    prompt_version: str = "v1",
    read_timeout: float | None = None,
) -> tuple[T, LLMResponse]:
    """Call ``client.complete`` and validate against ``schema`` with at most one repair round.

    Never falls back to another provider on schema failure — repair handles malformed output.
    """
    resp = client.complete(
        system,
        user,
        tag=tag,
        prompt_version=prompt_version,
        json_mode=True,
        read_timeout=read_timeout,
    )
    first_err = ""
    try:
        parsed = extract_json(resp.text)
        return schema.model_validate(parsed), resp
    except (ValueError, ValidationError, json.JSONDecodeError) as exc:
        first_err = str(exc)

    repair_user = (
        f"{user}\n\n"
        "Your previous reply did not match the required JSON schema.\n"
        f"Previous reply:\n{resp.text[:2000]}\n\n"
        f"Validation errors:\n{first_err[:1500]}\n\n"
        f"Return ONLY valid JSON matching this schema:\n{json.dumps(schema.model_json_schema())}"
    )
    repaired = client.complete(
        system,
        repair_user,
        tag=f"{tag}-repair" if tag else "repair",
        prompt_version=prompt_version,
        json_mode=True,
        read_timeout=read_timeout,
    )
    combined_usage = Usage(
        input_tokens=resp.usage.input_tokens + repaired.usage.input_tokens,
        output_tokens=resp.usage.output_tokens + repaired.usage.output_tokens,
    )
    merged = repaired.model_copy(
        update={
            "usage": combined_usage,
            "latency_ms": resp.latency_ms + repaired.latency_ms,
            "attempts": resp.attempts + repaired.attempts,
            "cost_usd": round(resp.cost_usd + repaired.cost_usd, 8),
            "cached": resp.cached and repaired.cached,
        }
    )
    try:
        parsed = extract_json(repaired.text)
        return schema.model_validate(parsed), merged
    except (ValueError, ValidationError, json.JSONDecodeError) as exc:
        raise StructuredOutputError(
            f"{schema.__name__} validation failed after 1 repair round",
            raw_reply=repaired.text,
            errors=str(exc),
        ) from exc
