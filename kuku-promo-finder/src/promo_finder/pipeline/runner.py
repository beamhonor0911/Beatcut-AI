"""Typed 7-stage pipeline runner emitting ProgressEvent and returning frozen RunResult."""

from __future__ import annotations

import json
import time
import uuid
from collections.abc import Callable
from pathlib import Path
from typing import Any

from promo_finder.config import Settings
from promo_finder.domain.models import (
    ImprovementRecord,
    ProgressEvent,
    PromoRecord,
    RunResult,
    SegmentModel,
    StageMetrics,
)
from promo_finder.domain.schemas import (
    AdCopy,
    ClipRating,
    ImprovedClip,
    JudgeOut,
    ProposedPromo,
    ProposerOut,
)
from promo_finder.ingest.parser import Episode, beat_lookup, compact_transcript, fmt, parse_show
from promo_finder.ingest.sanitize import repeats_long_dialogue_line, wrap_script_data
from promo_finder.llm.base import LLMClient, StructuredOutputError, complete_structured
from promo_finder.llm.router import AllProvidersFailedError
from promo_finder.observability.metrics import StageTimer, aggregate_run_metrics, build_manifest
from promo_finder.pipeline.budget import DailyBudget
from promo_finder.pipeline.clips import check_promo, duration, make_segment
from promo_finder.pipeline.ranking import business_score, select_launch_batch
from promo_finder.pipeline.stages import judge_rules, propose_rules
from promo_finder.prompts.registry import load_prompt

ProgressCallback = Callable[[ProgressEvent], None]


def _seg_models(raw_segs: list[dict[str, Any]]) -> tuple[SegmentModel, ...]:
    return tuple(
        SegmentModel(
            episode=int(s["episode"]),
            start=float(s["start"]),
            end=float(s["end"]),
            start_beat=str(s["start_beat"]),
            end_beat=str(s["end_beat"]),
            start_ts=str(s.get("start_ts") or fmt(float(s["start"]))),
            end_ts=str(s.get("end_ts") or fmt(float(s["end"]))),
        )
        for s in raw_segs
    )


def _build_validated(
    proposed: ProposedPromo,
    lookup: dict[str, Any],
    eps_by_num: dict[int, Episode],
) -> tuple[dict[str, Any] | None, list[str]]:
    built_segs: list[dict[str, Any]] = []
    problems: list[str] = []
    for ref in proposed.segments:
        s_beat = lookup.get(ref.start_beat)
        e_beat = lookup.get(ref.end_beat)
        if s_beat is None:
            problems.append(f"unknown beat ID {ref.start_beat!r}")
            continue
        if e_beat is None:
            problems.append(f"unknown beat ID {ref.end_beat!r}")
            continue
        if s_beat.episode != e_beat.episode:
            problems.append(f"segment crosses episodes ({ref.start_beat}..{ref.end_beat})")
            continue
        ep = eps_by_num[s_beat.episode]
        seg = make_segment(s_beat, e_beat, ep)
        built_segs.append(seg)

    if problems or not built_segs:
        return None, problems or ["no valid segments"]

    promo: dict[str, Any] = {
        "segments": built_segs,
        "hook_beat": proposed.hook_beat,
        "cliffhanger_beat": proposed.cliffhanger_beat,
        "hook": proposed.hook,
        "cliffhanger": proposed.cliffhanger,
        "why": proposed.why,
        "duration": round(duration(built_segs), 2),
    }
    check_errs = list(check_promo(promo, lookup, eps_by_num))
    return promo, check_errs


def _emit(cb: ProgressCallback | None, event: ProgressEvent) -> None:
    if cb is not None:
        cb(event)


def run_pipeline(
    show_dir: Path,
    settings: Settings,
    client: LLMClient | None = None,
    *,
    show_name: str | None = None,
    budget: DailyBudget | None = None,
    on_progress: ProgressCallback | None = None,
) -> RunResult:
    """Execute all 7 runtime stages and return a frozen ``RunResult``."""
    run_id = uuid.uuid4().hex[:10]
    name = show_name or show_dir.name
    warnings: list[str] = []
    stage_metrics: list[StageMetrics] = []
    prompt_versions: dict[str, str] = {}

    use_llm = client is not None
    if use_llm and budget is not None and not budget.can_spend(1):
        warnings.append("Daily shared token budget exhausted; fell back to rules baseline.")
        use_llm = False

    # ── Stage 1: Parse ────────────────────────────────────────────────────────
    t0 = time.perf_counter()
    _emit(on_progress, ProgressEvent(stage="parse", status="started", detail=name))
    eps = parse_show(show_dir)
    eps = eps[: settings.max_episodes_per_run]
    lookup = beat_lookup(eps)
    eps_by_num = {e.number: e for e in eps}
    m_parse = StageTimer("parse").build((time.perf_counter() - t0) * 1000)
    stage_metrics.append(m_parse)
    _emit(
        on_progress,
        ProgressEvent(stage="parse", status="completed", detail=f"{len(eps)} eps", metrics=m_parse),
    )

    # ── Stage 2: Score (keyword baseline floor) ───────────────────────────────
    t0 = time.perf_counter()
    _emit(on_progress, ProgressEvent(stage="score", status="started"))
    rule_candidates: list[dict[str, Any]] = []
    for ep in eps:
        rule_candidates.extend(propose_rules(ep, lookup, eps_by_num))
    m_score = StageTimer("score").build((time.perf_counter() - t0) * 1000)
    stage_metrics.append(m_score)
    _emit(
        on_progress,
        ProgressEvent(
            stage="score",
            status="completed",
            detail=f"{len(rule_candidates)} baseline clips",
            metrics=m_score,
        ),
    )

    # ── Stage 3: Propose ──────────────────────────────────────────────────────
    propose_tmpl = load_prompt("propose")
    prompt_versions["propose"] = propose_tmpl.version
    t_propose = StageTimer("propose", prompt_version=propose_tmpl.version)
    t0 = time.perf_counter()
    _emit(on_progress, ProgressEvent(stage="propose", status="started"))
    raw_proposals: list[tuple[ProposedPromo, Episode]] = []
    if use_llm and client is not None:
        for ep in eps:
            tx = wrap_script_data(compact_transcript(ep), max_chars=settings.max_episode_chars)
            user_msg = f"Episode {ep.number}\n{tx}"
            try:
                out, resp = complete_structured(
                    client,
                    ProposerOut,
                    propose_tmpl.body,
                    user_msg,
                    tag=f"propose-E{ep.number:02d}",
                    prompt_version=propose_tmpl.version,
                )
                t_propose.add_response(resp)
                if budget is not None and not resp.cached:
                    budget.record(resp.usage.input_tokens + resp.usage.output_tokens)
                for p in out.promos:
                    raw_proposals.append((p, ep))
            except (StructuredOutputError, AllProvidersFailedError) as exc:
                t_propose.failures += 1
                warnings.append(f"Propose fallback on Ep {ep.number}: {exc}")
                use_llm = False
                break
            except Exception as exc:
                t_propose.failures += 1
                warnings.append(f"Propose error on Ep {ep.number}: {type(exc).__name__}")
    m_propose = t_propose.build((time.perf_counter() - t0) * 1000)
    stage_metrics.append(m_propose)
    _emit(on_progress, ProgressEvent(stage="propose", status="completed", metrics=m_propose))

    # ── Stage 4: Check and repair (max 1 LLM round) ───────────────────────────
    repair_tmpl = load_prompt("repair")
    prompt_versions["repair"] = repair_tmpl.version
    t_check = StageTimer("check_repair", prompt_version=repair_tmpl.version)
    t0 = time.perf_counter()
    _emit(on_progress, ProgressEvent(stage="check_repair", status="started"))
    valid_promos: list[dict[str, Any]] = []
    rejected: list[dict[str, Any]] = []
    total_checked = 0

    if raw_proposals:
        for prop, ep in raw_proposals:
            total_checked += 1
            built, probs = _build_validated(prop, lookup, eps_by_num)
            if built is not None and not probs:
                valid_promos.append(built)
                continue
            if use_llm and client is not None:
                tx = wrap_script_data(compact_transcript(ep), max_chars=settings.max_episode_chars)
                fix_user = (
                    f"Complaints: {'; '.join(probs)}\nPrevious proposal: {prop.model_dump_json()}\n{tx}"
                )
                try:
                    fixed, resp = complete_structured(
                        client,
                        ProposedPromo,
                        repair_tmpl.body,
                        fix_user,
                        tag=f"repair-E{ep.number:02d}",
                        prompt_version=repair_tmpl.version,
                    )
                    t_check.add_response(resp)
                    if budget is not None and not resp.cached:
                        budget.record(resp.usage.input_tokens + resp.usage.output_tokens)
                    rebuilt, probs2 = _build_validated(fixed, lookup, eps_by_num)
                    if rebuilt is not None and not probs2:
                        valid_promos.append(rebuilt)
                        continue
                    probs = probs2
                except Exception:
                    t_check.failures += 1
            rejected.append({"proposal": prop.model_dump(), "problems": probs})
    else:
        for cand in rule_candidates:
            total_checked += 1
            cand["judged_by"] = "rules baseline"
            valid_promos.append(cand)

    for idx, p in enumerate(valid_promos, 1):
        p["id"] = f"P{idx:03d}"

    m_check = t_check.build((time.perf_counter() - t0) * 1000)
    stage_metrics.append(m_check)
    _emit(on_progress, ProgressEvent(stage="check_repair", status="completed", metrics=m_check))

    # ── Stage 5: Rank-judge ───────────────────────────────────────────────────
    judge_tmpl = load_prompt("judge")
    prompt_versions["judge"] = judge_tmpl.version
    t_judge = StageTimer("rank_judge", prompt_version=judge_tmpl.version)
    t0 = time.perf_counter()
    _emit(on_progress, ProgressEvent(stage="rank_judge", status="started"))
    ratings_by_id: dict[str, ClipRating] = {}
    if use_llm and client is not None and valid_promos:
        clip_lines = []
        for p in valid_promos:
            clip_lines.append(
                f"CLIP {p['id']} ({p['duration']:.0f}s): Hook={p['hook']} | Cliff={p['cliffhanger']}"
            )
        judge_user = wrap_script_data("\n".join(clip_lines), max_chars=settings.max_episode_chars)
        try:
            j_out, resp = complete_structured(
                client,
                JudgeOut,
                judge_tmpl.body,
                judge_user,
                tag="rank-judge",
                prompt_version=judge_tmpl.version,
                read_timeout=max(settings.read_timeout_s, 60.0),
            )
            t_judge.add_response(resp)
            if budget is not None and not resp.cached:
                budget.record(resp.usage.input_tokens + resp.usage.output_tokens)
            for r in j_out.ratings:
                ratings_by_id[r.id] = r
        except (StructuredOutputError, AllProvidersFailedError) as exc:
            t_judge.failures += 1
            warnings.append(f"Judge fell back to rules baseline: {exc}")

    for p in valid_promos:
        rating = ratings_by_id.get(p["id"])
        if rating is not None:
            p["judge"] = rating.model_dump()
            p["judged_by"] = client.name if client is not None else "llm"
        else:
            p["judge"] = judge_rules(p, lookup, eps_by_num)
            p["judged_by"] = "rules baseline"

    m_judge = t_judge.build((time.perf_counter() - t0) * 1000)
    stage_metrics.append(m_judge)
    _emit(on_progress, ProgressEvent(stage="rank_judge", status="completed", metrics=m_judge))

    # ── Stage 6: Improve weak clips (re-checked against 20-60s rule) ──────────
    improve_tmpl = load_prompt("improve")
    prompt_versions["improve"] = improve_tmpl.version
    t_improve = StageTimer("improve", prompt_version=improve_tmpl.version)
    t0 = time.perf_counter()
    _emit(on_progress, ProgressEvent(stage="improve", status="started"))
    improvements: list[ImprovementRecord] = []

    if use_llm and client is not None:
        for p in valid_promos:
            j = p.get("judge", {})
            h_sc = int(j.get("hook_score", 0) or 0)
            resolved = bool(j.get("resolved_inside", False))
            if h_sc >= 6 and not resolved:
                continue
            ep_num = int(p["segments"][0]["episode"])
            ep = eps_by_num[ep_num]
            tx = wrap_script_data(compact_transcript(ep), max_chars=settings.max_episode_chars)
            imp_user = f"Promo {p['id']} (hook={h_sc}, resolved={resolved})\n{tx}"
            orig_segs = _seg_models(p["segments"])
            try:
                imp, resp = complete_structured(
                    client,
                    ImprovedClip,
                    improve_tmpl.body,
                    imp_user,
                    tag=f"improve-{p['id']}",
                    prompt_version=improve_tmpl.version,
                )
                t_improve.add_response(resp)
                if budget is not None and not resp.cached:
                    budget.record(resp.usage.input_tokens + resp.usage.output_tokens)
                cand_prop = ProposedPromo(
                    segments=imp.segments,
                    hook_beat=imp.segments[0].start_beat,
                    cliffhanger_beat=imp.segments[-1].end_beat,
                    hook=str(p["hook"])[:120],
                    cliffhanger=str(p["cliffhanger"])[:120],
                    why=str(p["why"])[:240],
                )
                rebuilt, probs = _build_validated(cand_prop, lookup, eps_by_num)
                if rebuilt is not None and not probs:
                    new_segs = _seg_models(rebuilt["segments"])
                    new_j = judge_rules(rebuilt, lookup, eps_by_num)
                    p["segments"] = rebuilt["segments"]
                    p["duration"] = rebuilt["duration"]
                    improvements.append(
                        ImprovementRecord(
                            promo_id=p["id"],
                            weaknesses=tuple(imp.weaknesses),
                            original_segments=orig_segs,
                            improved_segments=new_segs,
                            change_summary=imp.change_summary,
                            original_hook_score=h_sc,
                            improved_hook_score=int(new_j.get("hook_score", h_sc)),
                            original_cliff_score=int(j.get("cliffhanger_score", 0) or 0),
                            improved_cliff_score=int(new_j.get("cliffhanger_score", 0) or 0),
                            original_standalone_score=int(j.get("standalone_score", 0) or 0),
                            improved_standalone_score=int(new_j.get("standalone_score", 0) or 0),
                            accepted=True,
                        )
                    )
                else:
                    improvements.append(
                        ImprovementRecord(
                            promo_id=p["id"],
                            weaknesses=tuple(imp.weaknesses),
                            original_segments=orig_segs,
                            change_summary=imp.change_summary,
                            original_hook_score=h_sc,
                            accepted=False,
                            rejection_reason="; ".join(probs),
                        )
                    )
            except Exception as exc:
                t_improve.failures += 1
                warnings.append(f"Improve skipped on {p['id']}: {type(exc).__name__}")

    m_improve = t_improve.build((time.perf_counter() - t0) * 1000)
    stage_metrics.append(m_improve)
    _emit(on_progress, ProgressEvent(stage="improve", status="completed", metrics=m_improve))

    # Rank + launch batch
    for p in valid_promos:
        sc, _ = business_score(p)
        p["score"] = sc
    valid_promos.sort(key=lambda x: x["score"], reverse=True)
    launch_batch = select_launch_batch(valid_promos)
    launch_ids = {p["id"]: i for i, p in enumerate(launch_batch, 1)}

    # ── Stage 7: Ad copy (launch batch only) ──────────────────────────────────
    ad_tmpl = load_prompt("ad_copy")
    prompt_versions["ad_copy"] = ad_tmpl.version
    t_ad = StageTimer("ad_copy", prompt_version=ad_tmpl.version)
    t0 = time.perf_counter()
    _emit(on_progress, ProgressEvent(stage="ad_copy", status="started"))
    ad_copies: dict[str, AdCopy] = {}
    if use_llm and client is not None:
        for p in launch_batch:
            ep_num = int(p["segments"][0]["episode"])
            ep_text = compact_transcript(eps_by_num[ep_num])
            ad_user = json.dumps(
                {
                    "promo_id": p["id"],
                    "hook": p["hook"],
                    "cliffhanger": p["cliffhanger"],
                    "angle": p.get("judge", {}).get("angle", ""),
                }
            )
            try:
                copy_obj, resp = complete_structured(
                    client,
                    AdCopy,
                    ad_tmpl.body,
                    ad_user,
                    tag=f"ad-copy-{p['id']}",
                    prompt_version=ad_tmpl.version,
                )
                t_ad.add_response(resp)
                if budget is not None and not resp.cached:
                    budget.record(resp.usage.input_tokens + resp.usage.output_tokens)
                if repeats_long_dialogue_line(copy_obj.primary_text, ep_text):
                    warnings.append(f"Ad copy for {p['id']} repeats a 12+ word line verbatim.")
                ad_copies[p["id"]] = copy_obj
            except Exception as exc:
                t_ad.failures += 1
                warnings.append(f"Ad copy skipped on {p['id']}: {type(exc).__name__}")
    m_ad = t_ad.build((time.perf_counter() - t0) * 1000)
    stage_metrics.append(m_ad)
    _emit(on_progress, ProgressEvent(stage="ad_copy", status="completed", metrics=m_ad))

    imp_map = {rec.promo_id: rec for rec in improvements}
    records = tuple(
        PromoRecord(
            id=str(p["id"]),
            segments=_seg_models(p["segments"]),
            duration=float(p["duration"]),
            hook=str(p["hook"]),
            cliffhanger=str(p["cliffhanger"]),
            why=str(p["why"]),
            score=float(p.get("score", 0.0)),
            hook_score=float(p.get("judge", {}).get("hook_score", 0.0) or 0.0),
            cliff_score=float(p.get("judge", {}).get("cliffhanger_score", 0.0) or 0.0),
            standalone_score=float(p.get("judge", {}).get("standalone_score", 0.0) or 0.0),
            angle=str(p.get("judge", {}).get("angle", "mystery & threat")),
            ad_angle=str(p.get("judge", {}).get("ad_angle", "")),
            spoiler_risk=p.get("judge", {}).get("spoiler_risk", "low"),
            resolved_inside=bool(p.get("judge", {}).get("resolved_inside", False)),
            confusing=str(p.get("judge", {}).get("confusing", "")),
            verdict=p.get("judge", {}).get("verdict", "maybe"),
            launch_slot=launch_ids.get(str(p["id"])),
            judged_by=str(p.get("judged_by", "")),
            ad_copy=ad_copies.get(str(p["id"])),
            improvement=imp_map.get(str(p["id"])),
        )
        for p in valid_promos
    )

    pass_rate = (len(valid_promos) / total_checked) if total_checked > 0 else 1.0
    metrics = aggregate_run_metrics(
        stage_metrics,
        promos_found=len(records),
        rule_pass_rate=pass_rate,
    )
    manifest = build_manifest(
        run_id=run_id,
        show_name=name,
        model_chain=(client.name,) if client is not None else ("rules-baseline",),
        prompt_versions=prompt_versions,
        settings_snapshot={
            "max_episodes_per_run": settings.max_episodes_per_run,
            "daily_token_budget": settings.daily_token_budget,
        },
        metrics=metrics,
    )
    return RunResult(
        run_id=run_id,
        show_name=name,
        episodes_count=len(eps),
        promos=records,
        rejected=tuple(rejected),
        improvements=tuple(improvements),
        warnings=tuple(warnings),
        metrics=metrics,
        manifest=manifest,
    )
