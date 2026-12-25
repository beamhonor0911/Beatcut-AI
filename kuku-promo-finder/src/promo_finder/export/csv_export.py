"""CSV export for marketing teams (no full transcripts included)."""

from __future__ import annotations

import csv
import io

from promo_finder.domain.models import RunResult

CSV_COLUMNS = [
    "id",
    "launch_slot",
    "episode",
    "start",
    "end",
    "duration_s",
    "score",
    "hook_score",
    "cliff_score",
    "standalone_score",
    "angle",
    "verdict",
    "approved",
    "ad_headline",
    "ad_text",
    "cta",
]


def export_csv(
    result: RunResult,
    *,
    decisions: dict[str, str] | None = None,
    approved_only: bool = False,
) -> str:
    dec = decisions or {}
    buf = io.StringIO()
    writer = csv.DictWriter(buf, fieldnames=CSV_COLUMNS)
    writer.writeheader()
    for p in result.promos:
        approved = dec.get(p.id, "") == "approve"
        if approved_only and not approved:
            continue
        first = p.segments[0]
        last = p.segments[-1]
        writer.writerow(
            {
                "id": p.id,
                "launch_slot": p.launch_slot or "",
                "episode": first.episode,
                "start": first.start_ts,
                "end": last.end_ts,
                "duration_s": round(p.duration, 2),
                "score": round(p.score, 2),
                "hook_score": round(p.hook_score, 2),
                "cliff_score": round(p.cliff_score, 2),
                "standalone_score": round(p.standalone_score, 2),
                "angle": p.angle,
                "verdict": p.verdict,
                "approved": approved,
                "ad_headline": p.ad_copy.headline if p.ad_copy else "",
                "ad_text": p.ad_copy.primary_text if p.ad_copy else "",
                "cta": p.ad_copy.cta if p.ad_copy else "",
            }
        )
    return buf.getvalue()
