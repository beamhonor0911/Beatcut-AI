"""Eval report comparison with regression exit-code thresholds."""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any


def compare_reports(
    baseline_path: Path,
    current_path: Path,
    *,
    max_mean_drop: float = 0.3,
    max_pass_rate_drop_pts: float = 5.0,
) -> tuple[bool, list[str]]:
    base: dict[str, Any] = json.loads(baseline_path.read_text(encoding="utf-8"))
    curr: dict[str, Any] = json.loads(current_path.read_text(encoding="utf-8"))
    failures: list[str] = []

    base_pass = float(base.get("layer1_pass_rate", 0.0)) * 100.0
    curr_pass = float(curr.get("layer1_pass_rate", 0.0)) * 100.0
    if base_pass - curr_pass > max_pass_rate_drop_pts:
        failures.append(f"layer1_pass_rate dropped {base_pass:.1f}% -> {curr_pass:.1f}%")

    base_means: dict[str, float] = base.get("criteria_means", {})
    curr_means: dict[str, float] = curr.get("criteria_means", {})
    for key, b_val in base_means.items():
        if key in curr_means and (float(b_val) - float(curr_means[key])) > max_mean_drop:
            failures.append(f"{key} dropped {b_val:.2f} -> {curr_means[key]:.2f}")

    return len(failures) == 0, failures


def to_markdown_table(report: dict[str, Any]) -> str:
    means = report.get("criteria_means", {})
    return (
        "| Suite | Cases | Layer 1 pass rate | Hook | Clarity | Cliffhanger | Cost (USD) |\n"
        "|---|---:|---:|---:|---:|---:|---:|\n"
        f"| {report.get('suite', 'golden')} ({report.get('judge_model', 'unknown')}) | "
        f"{report.get('cases', 0)} | "
        f"{report.get('layer1_pass_rate', 0.0):.1%} | "
        f"{means.get('hook_strength', 0.0):.2f} | "
        f"{means.get('clarity', 0.0):.2f} | "
        f"{means.get('cliffhanger', 0.0):.2f} | "
        f"${report.get('total_cost_usd', 0.0):.4f} |\n"
    )
