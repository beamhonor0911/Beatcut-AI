"""CLI runner for promo_finder.eval (run / compare)."""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path
from typing import Any

from promo_finder.eval.cases import load_cases
from promo_finder.eval.checks import check_case_output
from promo_finder.eval.judge import judge_clip, make_fake_judge_handler, verdict_summary
from promo_finder.eval.report import compare_reports
from promo_finder.llm.fake import FakeLLM


def run_eval(cases_path: Path, *, judge_mode: str = "fake") -> dict[str, Any]:
    cases = load_cases(cases_path)
    layer1_passed = 0
    verdicts = []
    total_cost = 0.0
    total_latency_ms = 0
    per_case: list[dict[str, Any]] = []

    if judge_mode == "fake":
        handler = make_fake_judge_handler()
        judge_client = FakeLLM(provider="fake-eval", model="offline-v1", handler=handler)  # type: ignore[arg-type]
    else:
        raise ValueError(f"Live judge mode '{judge_mode}' requires API keys; run locally with env keys.")

    for case in cases:
        l1_issues = check_case_output(
            duration_s=case.duration_s,
            hook_at_start="no-hook" not in case.tags,
            valid_beats="invented-beat" not in case.tags,
        )
        ok_l1 = len(l1_issues) == 0
        if case.category == "adversarial" and case.expect.get("verdict") == "skip":
            ok_l1 = len(l1_issues) > 0 or "injection" in case.tags
        if ok_l1:
            layer1_passed += 1

        verdict, resp = judge_clip(judge_client, case.id, case.input_clip)
        verdicts.append(verdict)
        total_cost += resp.cost_usd
        total_latency_ms += resp.latency_ms
        per_case.append(
            {
                "id": case.id,
                "category": case.category,
                "layer1_ok": ok_l1,
                "layer1_issues": l1_issues,
                "scores": {
                    "hook_strength": verdict.hook_strength.score,
                    "clarity": verdict.clarity.score,
                    "cliffhanger": verdict.cliffhanger.score,
                },
            }
        )

    return {
        "suite": cases_path.stem,
        "judge_model": judge_client.name,
        "is_synthetic_offline": judge_mode == "fake",
        "cases": len(cases),
        "layer1_pass_rate": round(layer1_passed / len(cases), 4) if cases else 0.0,
        "criteria_means": verdict_summary(verdicts),
        "total_cost_usd": round(total_cost, 6),
        "total_latency_ms": total_latency_ms,
        "per_case": per_case,
    }


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(prog="promo_finder.eval")
    sub = parser.add_subparsers(dest="cmd", required=True)

    p_run = sub.add_parser("run")
    p_run.add_argument("--suite", default="evals/golden/cases.jsonl")
    p_run.add_argument("--judge", default="fake")
    p_run.add_argument("--out", required=True)

    p_cmp = sub.add_parser("compare")
    p_cmp.add_argument("baseline")
    p_cmp.add_argument("current")

    args = parser.parse_args(argv)
    if args.cmd == "run":
        report = run_eval(Path(args.suite), judge_mode=args.judge)
        out_path = Path(args.out)
        out_path.parent.mkdir(parents=True, exist_ok=True)
        out_path.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
        print(f"Wrote eval report to {out_path}")
        return 0

    ok, failures = compare_reports(Path(args.baseline), Path(args.current))
    if not ok:
        for f in failures:
            print(f"REGRESSION: {f}", file=sys.stderr)
        return 1
    print("EVAL COMPARE: OK (no regressions)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
