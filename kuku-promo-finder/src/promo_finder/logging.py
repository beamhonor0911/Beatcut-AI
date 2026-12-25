"""Structured JSON logging with secret-key redaction and run_id contextvar."""

from __future__ import annotations

import logging
from collections.abc import MutableMapping
from contextvars import ContextVar
from typing import Any

import structlog

run_id_var: ContextVar[str] = ContextVar("run_id", default="")

_SENSITIVE_SUBSTRINGS = ("key", "token", "authorization", "password", "secret")


def _drop_secrets(
    _logger: Any, _method: str, event_dict: MutableMapping[str, Any]
) -> MutableMapping[str, Any]:
    for k in list(event_dict.keys()):
        low = k.lower()
        if any(s in low for s in _SENSITIVE_SUBSTRINGS) and low not in (
            "tokens_in",
            "tokens_out",
            "token_budget",
        ):
            event_dict[k] = "[REDACTED]"
    return event_dict


def _inject_run_id(
    _logger: Any, _method: str, event_dict: MutableMapping[str, Any]
) -> MutableMapping[str, Any]:
    rid = run_id_var.get()
    if rid and "run_id" not in event_dict:
        event_dict["run_id"] = rid
    return event_dict


def configure_logging(level: int = logging.INFO) -> None:
    structlog.configure(
        processors=[
            structlog.processors.TimeStamper(fmt="iso", utc=True),
            structlog.stdlib.add_log_level,
            _inject_run_id,
            _drop_secrets,
            structlog.processors.JSONRenderer(),
        ],
        wrapper_class=structlog.make_filtering_bound_logger(level),
        context_class=dict,
        logger_factory=structlog.PrintLoggerFactory(),
        cache_logger_on_first_use=True,
    )


def get_logger(name: str = "promo_finder") -> Any:
    return structlog.get_logger(name)
