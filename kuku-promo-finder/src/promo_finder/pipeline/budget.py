"""Process-wide daily token budget guard for shared API keys."""

from __future__ import annotations

import threading
from datetime import UTC, datetime


class BudgetExceededError(RuntimeError):
    """Raised when the shared daily token budget is exhausted."""


class DailyBudget:
    """Thread-safe UTC daily call and token tracker."""

    def __init__(self, daily_token_budget: int = 300_000) -> None:
        self.daily_token_budget = daily_token_budget
        self._lock = threading.Lock()
        self._day = _utc_day()
        self._tokens_used = 0
        self._calls_used = 0

    def _roll_if_new_day(self) -> None:
        today = _utc_day()
        if today != self._day:
            self._day = today
            self._tokens_used = 0
            self._calls_used = 0

    def can_spend(self, estimated_tokens: int = 1) -> bool:
        with self._lock:
            self._roll_if_new_day()
            return (self._tokens_used + max(estimated_tokens, 0)) <= self.daily_token_budget

    def record(self, tokens: int) -> None:
        with self._lock:
            self._roll_if_new_day()
            self._tokens_used += max(tokens, 0)
            self._calls_used += 1

    def remaining(self) -> int:
        with self._lock:
            self._roll_if_new_day()
            return max(0, self.daily_token_budget - self._tokens_used)

    def snapshot(self) -> dict[str, int | str]:
        with self._lock:
            self._roll_if_new_day()
            return {
                "day_utc": self._day,
                "tokens_used": self._tokens_used,
                "calls_used": self._calls_used,
                "daily_token_budget": self.daily_token_budget,
                "remaining": max(0, self.daily_token_budget - self._tokens_used),
            }


def _utc_day() -> str:
    return datetime.now(UTC).strftime("%Y-%m-%d")
