import json
from pathlib import Path

from promo_finder.config import Settings
from promo_finder.domain.models import RunResult
from promo_finder.eval.judge import spearman_correlation
from promo_finder.eval.report import compare_reports
from promo_finder.eval.runner import run_eval
from promo_finder.export.csv_export import CSV_COLUMNS, export_csv
from promo_finder.export.json_export import export_json
from promo_finder.export.markdown_export import export_markdown
from promo_finder.pipeline.runner import run_pipeline


def test_eval_runner_and_regression_compare(tmp_path: Path) -> None:
    cases = Path(__file__).resolve().parents[2] / "evals" / "golden" / "cases.jsonl"
    rep = run_eval(cases, judge_mode="fake")
    assert rep["cases"] == 30
    assert rep["is_synthetic_offline"] is True
    assert rep["layer1_pass_rate"] == 0.9667  # 29/30: semantic "resolved" needs Layer 3 judge

    b = tmp_path / "base.json"
    c = tmp_path / "bad.json"
    b.write_text(json.dumps(rep), encoding="utf-8")
    bad = {**rep, "criteria_means": {k: v - 0.5 for k, v in rep["criteria_means"].items()}}
    c.write_text(json.dumps(bad), encoding="utf-8")
    ok, failures = compare_reports(b, c)
    assert ok is False
    assert len(failures) == 3


def test_spearman_correlation() -> None:
    assert spearman_correlation([1, 2, 3, 4], [10, 20, 30, 40]) == 1.0
    assert spearman_correlation([1, 2, 3, 4], [40, 30, 20, 10]) == -1.0


def test_exports_round_trip(synthetic_show_dir: Path) -> None:
    res = run_pipeline(synthetic_show_dir, Settings(), None)
    j = export_json(res)
    reloaded = RunResult.model_validate_json(j)
    assert reloaded.run_id == res.run_id
    csv_txt = export_csv(res)
    assert csv_txt.splitlines()[0] == ",".join(CSV_COLUMNS)
    md_txt = export_markdown(res)
    assert "## Launch Batch" in md_txt
