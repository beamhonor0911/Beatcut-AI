"""Layer 1 deterministic checks and Layer 2 retrieval metrics."""

from __future__ import annotations

from typing import Any

from promo_finder.ingest.sanitize import repeats_long_dialogue_line


def check_case_output(
    *,
    duration_s: float,
    hook_at_start: bool,
    valid_beats: bool,
    ad_headline: str = "",
    ad_text: str = "",
    cta: str = "",
    transcript: str = "",
) -> list[str]:
    issues: list[str] = []
    if not (20.0 <= duration_s <= 60.0):
        issues.append(f"duration {duration_s:.1f}s outside 20-60s")
    if not hook_at_start:
        issues.append("hook not in opening 3s")
    if not valid_beats:
        issues.append("unknown or invented beat ID")
    if ad_headline and len(ad_headline) > 60:
        issues.append("ad headline exceeds 60 chars")
    if ad_text:
        if len(ad_text) > 220:
            issues.append("ad primary_text exceeds 220 chars")
        if "http" in ad_text.lower() or "http" in ad_headline.lower():
            issues.append("ad copy contains link")
        if not cta.strip():
            issues.append("ad copy missing CTA")
        if transcript and repeats_long_dialogue_line(ad_text, transcript, min_words=12):
            issues.append("ad copy copies 12+ word dialogue verbatim")
    return issues


def retrieval_metrics(
    predicted_ids: list[str],
    gold_ids: set[str],
    *,
    ks: tuple[int, ...] = (5, 10),
) -> dict[str, Any]:
    pred_set = set(predicted_ids)
    hits = len(pred_set & gold_ids)
    recall = (hits / len(gold_ids)) if gold_ids else 0.0
    precision = (hits / len(predicted_ids)) if predicted_ids else 0.0
    out: dict[str, Any] = {
        "hits": hits,
        "gold_count": len(gold_ids),
        "recall": round(recall, 4),
        "precision": round(precision, 4),
    }
    for k in ks:
        top = set(predicted_ids[:k])
        out[f"hits@{k}"] = len(top & gold_ids)
        out[f"recall@{k}"] = round((len(top & gold_ids) / len(gold_ids)) if gold_ids else 0.0, 4)
    return out
