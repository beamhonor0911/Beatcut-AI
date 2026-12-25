"""Run-level and stage-level telemetry aggregation + manifest builder."""

from __future__ import annotations

import math
import shutil
import subprocess
from typing import Any

from promo_finder.domain.models import RunManifest, RunMetrics, StageMetrics
from promo_finder.llm.base import LLMResponse


def percentile(values: list[float], pct: float) -> float:
    if not values:
        return 0.0
    ordered = sorted(values)
    idx = max(0, min(len(ordered) - 1, math.ceil((pct / 100.0) * len(ordered)) - 1))
    return round(float(ordered[idx]), 2)


class StageTimer:
    """Collects LLMResponse stats for one pipeline stage."""

    def __init__(self, stage: str, prompt_version: str = "") -> None:
        self.stage = stage
        self.prompt_version = prompt_version
        self.calls = 0
        self.cache_hits = 0
        self.tokens_in = 0
        self.tokens_out = 0
        self.cost_usd = 0.0
        self.latencies: list[float] = []
        self.fallbacks = 0
        self.failures = 0

    def add_response(self, resp: LLMResponse) -> None:
        self.calls += 1
        if resp.cached:
            self.cache_hits += 1
        self.tokens_in += resp.usage.input_tokens
        self.tokens_out += resp.usage.output_tokens
        self.cost_usd += resp.cost_usd
        self.latencies.append(float(resp.latency_ms))
        if resp.fell_back:
            self.fallbacks += 1

    def build(self, elapsed_ms: float) -> StageMetrics:
        return StageMetrics(
            stage=self.stage,
            prompt_version=self.prompt_version,
            calls=self.calls,
            cache_hits=self.cache_hits,
            tokens_in=self.tokens_in,
            tokens_out=self.tokens_out,
            cost_usd=round(self.cost_usd, 8),
            latency_ms=round(elapsed_ms, 2),
            p50_latency_ms=percentile(self.latencies, 50),
            p95_latency_ms=percentile(self.latencies, 95),
            fallbacks=self.fallbacks,
            failures=self.failures,
        )


def aggregate_run_metrics(
    stages: list[StageMetrics],
    *,
    promos_found: int,
    rule_pass_rate: float,
) -> RunMetrics:
    latencies = [s.p95_latency_ms for s in stages if s.p95_latency_ms > 0]
    p50s = [s.p50_latency_ms for s in stages if s.p50_latency_ms > 0]
    return RunMetrics(
        stages=tuple(stages),
        total_calls=sum(s.calls for s in stages),
        total_cache_hits=sum(s.cache_hits for s in stages),
        total_tokens_in=sum(s.tokens_in for s in stages),
        total_tokens_out=sum(s.tokens_out for s in stages),
        total_cost_usd=round(sum(s.cost_usd for s in stages), 8),
        p50_latency_ms=percentile(p50s, 50),
        p95_latency_ms=percentile(latencies, 95),
        total_fallbacks=sum(s.fallbacks for s in stages),
        rule_pass_rate=round(rule_pass_rate, 4),
        promos_found=promos_found,
    )


def current_git_sha() -> str:
    try:
        git_bin = shutil.which("git")
        if not git_bin:
            return "unknown"
        out = subprocess.check_output(  # noqa: S603
            [git_bin, "rev-parse", "--short", "HEAD"],
            stderr=subprocess.DEVNULL,
            text=True,
        )
        return out.strip() or "unknown"
    except Exception:
        return "unknown"


def build_manifest(
    *,
    run_id: str,
    show_name: str,
    model_chain: tuple[str, ...],
    prompt_versions: dict[str, str],
    settings_snapshot: dict[str, Any],
    metrics: RunMetrics,
) -> RunManifest:
    return RunManifest(
        run_id=run_id,
        show_name=show_name,
        git_sha=current_git_sha(),
        model_chain=model_chain,
        prompt_versions=prompt_versions,
        settings_snapshot=settings_snapshot,
        metrics=metrics,
    )
