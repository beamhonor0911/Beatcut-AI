"""Markdown editor brief export."""

from __future__ import annotations

from promo_finder.domain.models import RunResult


def export_markdown(
    result: RunResult,
    *,
    decisions: dict[str, str] | None = None,
    approved_only: bool = False,
) -> str:
    dec = decisions or {}
    promos = [p for p in result.promos if not approved_only or dec.get(p.id) == "approve"]
    batch = sorted([p for p in promos if p.launch_slot is not None], key=lambda x: x.launch_slot or 999)
    lines = [
        f"# Promo Brief: {result.show_name}",
        "",
        f"Run ID: `{result.run_id}` | Episodes: {result.episodes_count} | "
        f"Promos: {len(promos)} | Rule pass rate: {result.metrics.rule_pass_rate:.0%}",
        "",
        "## Launch Batch",
        "",
        "| # | Clip | Sec | Angle | Score | Hook | Cliffhanger |",
        "|---|---|---|---|---|---|---|",
    ]
    for i, p in enumerate(batch or promos[:6], 1):
        segs = " + ".join(f"Ep{s.episode} {s.start_ts}-{s.end_ts}" for s in p.segments)
        lines.append(
            f"| {i} | {segs} | {p.duration:.0f} | {p.angle} | {p.score:.2f} | {p.hook} | {p.cliffhanger} |"
        )
    if result.warnings:
        lines.extend(["", "## Warnings", ""])
        lines.extend(f"- {w}" for w in result.warnings)
    return "\n".join(lines) + "\n"
