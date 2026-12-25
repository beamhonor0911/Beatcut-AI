"""Thread-safe token-bucket rate limiter per provider (RPM + TPM)."""

from __future__ import annotations

import threading
import time


class TokenBucketLimiter:
    """Enforces average requests-per-minute and tokens-per-minute ceilings."""

    def __init__(self, rpm: int = 30, tpm: int = 60_000) -> None:
        self.rpm = max(1, rpm)
        self.tpm = max(1, tpm)
        self._lock = threading.Lock()
        self._req_tokens = float(self.rpm)
        self._tok_tokens = float(self.tpm)
        self._last = time.monotonic()

    def _refill(self) -> None:
        now = time.monotonic()
        elapsed = max(0.0, now - self._last)
        self._last = now
        self._req_tokens = min(float(self.rpm), self._req_tokens + elapsed * (self.rpm / 60.0))
        self._tok_tokens = min(float(self.tpm), self._tok_tokens + elapsed * (self.tpm / 60.0))

    def acquire(self, est_tokens: int = 500) -> float:
        needed_tok = float(min(max(1, est_tokens), self.tpm))
        slept = 0.0
        while True:
            with self._lock:
                self._refill()
                if self._req_tokens >= 1.0 and self._tok_tokens >= needed_tok:
                    self._req_tokens -= 1.0
                    self._tok_tokens -= needed_tok
                    return slept
                wait_req = (1.0 - self._req_tokens) / (self.rpm / 60.0) if self._req_tokens < 1.0 else 0.0
                wait_tok = (
                    (needed_tok - self._tok_tokens) / (self.tpm / 60.0)
                    if self._tok_tokens < needed_tok
                    else 0.0
                )
                wait = max(wait_req, wait_tok, 0.01)
            time.sleep(wait)
            slept += wait
