"""Frozen domain and run-telemetry models shared across pipeline, eval, and export."""

from __future__ import annotations

from typing import Any, Literal

from pydantic import BaseModel, ConfigDict, Field

from .schemas import AdCopy, Angle, SpoilerRisk, Verdict


class BeatModel(BaseModel):
    model_config = ConfigDict(frozen=True)

    id: str
    episode: int
    index: int
    kind: Literal["CAMERA", "ACTION", "SOUND", "DIALOGUE"]
    start: float
    end: float
    text: str
    speaker: str = ""
    emotion: str = ""
    scene: int = 0


class EpisodeModel(BaseModel):
    model_config = ConfigDict(frozen=True)

    number: int
    logline: str = ""
    continuity: str = ""
    beats: tuple[BeatModel, ...] = ()
    file: str = ""


class SegmentModel(BaseModel):
    model_config = ConfigDict(frozen=True)

    episode: int
    start: float
    end: float
    start_beat: str
    end_beat: str
    start_ts: str
    end_ts: str


class ImprovementRecord(BaseModel):
    model_config = ConfigDict(frozen=True)

    promo_id: str
    weaknesses: tuple[str, ...] = ()
    original_segments: tuple[SegmentModel, ...] = ()
    improved_segments: tuple[SegmentModel, ...] = ()
    change_summary: str = ""
    original_hook_score: int = 0
    improved_hook_score: int = 0
    original_cliff_score: int = 0
    improved_cliff_score: int = 0
    original_standalone_score: int = 0
    improved_standalone_score: int = 0
    accepted: bool = False
    rejection_reason: str = ""


class PromoRecord(BaseModel):
    model_config = ConfigDict(frozen=True)

    id: str
    segments: tuple[SegmentModel, ...]
    duration: float
    hook: str
    cliffhanger: str
    why: str
    score: float = 0.0
    hook_score: float = 0.0
    cliff_score: float = 0.0
    standalone_score: float = 0.0
    angle: Angle | str = "mystery & threat"
    ad_angle: str = ""
    spoiler_risk: SpoilerRisk = "low"
    resolved_inside: bool = False
    confusing: str = ""
    verdict: Verdict = "maybe"
    launch_slot: int | None = None
    post_reason: str = ""
    needs_human_check: str = ""
    judged_by: str = ""
    ad_copy: AdCopy | None = None
    improvement: ImprovementRecord | None = None


class StageMetrics(BaseModel):
    model_config = ConfigDict(frozen=True)

    stage: str
    prompt_version: str = ""
    calls: int = 0
    cache_hits: int = 0
    tokens_in: int = 0
    tokens_out: int = 0
    cost_usd: float = 0.0
    latency_ms: float = 0.0
    p50_latency_ms: float = 0.0
    p95_latency_ms: float = 0.0
    fallbacks: int = 0
    failures: int = 0


class RunMetrics(BaseModel):
    model_config = ConfigDict(frozen=True)

    stages: tuple[StageMetrics, ...] = ()
    total_calls: int = 0
    total_cache_hits: int = 0
    total_tokens_in: int = 0
    total_tokens_out: int = 0
    total_cost_usd: float = 0.0
    p50_latency_ms: float = 0.0
    p95_latency_ms: float = 0.0
    total_fallbacks: int = 0
    rule_pass_rate: float = 0.0
    promos_found: int = 0


class ProgressEvent(BaseModel):
    model_config = ConfigDict(frozen=True)

    stage: str
    status: Literal["started", "completed", "warning", "failed"]
    detail: str = ""
    metrics: StageMetrics | None = None


class RunManifest(BaseModel):
    model_config = ConfigDict(frozen=True)

    run_id: str
    show_name: str
    git_sha: str = "unknown"
    model_chain: tuple[str, ...] = ()
    prompt_versions: dict[str, str] = Field(default_factory=dict)
    settings_snapshot: dict[str, Any] = Field(default_factory=dict)
    metrics: RunMetrics


class RunResult(BaseModel):
    model_config = ConfigDict(frozen=True)

    run_id: str
    show_name: str
    episodes_count: int
    promos: tuple[PromoRecord, ...]
    rejected: tuple[dict[str, Any], ...] = ()
    duplicates: tuple[dict[str, Any], ...] = ()
    improvements: tuple[ImprovementRecord, ...] = ()
    warnings: tuple[str, ...] = ()
    metrics: RunMetrics
    manifest: RunManifest
