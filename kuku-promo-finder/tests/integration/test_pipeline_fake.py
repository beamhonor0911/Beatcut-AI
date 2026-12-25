import json
from pathlib import Path

from promo_finder.config import Settings
from promo_finder.llm.fake import FakeLLM
from promo_finder.pipeline.runner import run_pipeline


def _make_handler() -> object:
    def handle(_sys: str, user: str, tag: str) -> str:
        if tag.startswith("propose-E"):
            ep = int(tag.split("E")[1])
            end_map = {1: "E01-B010", 2: "E02-B009", 3: "E03-B009", 4: "E04-B008", 5: "E05-B008"}
            eb = end_map.get(ep, f"E{ep:02d}-B008")
            sb = f"E{ep:02d}-B001"
            return json.dumps(
                {
                    "promos": [
                        {
                            "segments": [{"start_beat": sb, "end_beat": eb}],
                            "hook_beat": sb,
                            "cliffhanger_beat": eb,
                            "hook": "Dramatic opener hits immediately.",
                            "cliffhanger": "Cuts on an unresolved shock.",
                            "why": "Strong tension for cold scrollers.",
                        }
                    ]
                }
            )
        if tag == "rank-judge":
            return json.dumps(
                {
                    "ratings": [
                        {
                            "id": "P001",
                            "hook_score": 4,
                            "cliffhanger_score": 8,
                            "standalone_score": 7,
                            "resolved_inside": True,
                            "angle": "secret & reveal",
                            "spoiler_risk": "low",
                            "ad_angle": "Auditor exposes CEO",
                            "verdict": "maybe",
                        }
                    ]
                }
            )
        if tag.startswith("improve-"):
            # Deliberately return a clip that is too short (fails 20-60s rule) -> must be rejected
            return json.dumps(
                {
                    "promo_id": tag.removeprefix("improve-"),
                    "weaknesses": ["slow opening"],
                    "segments": [{"start_beat": "E01-B001", "end_beat": "E01-B002"}],
                    "change_summary": "Trimmed too aggressively.",
                }
            )
        if tag.startswith("ad-copy-"):
            pid = tag.removeprefix("ad-copy-")
            return json.dumps(
                {
                    "promo_id": pid,
                    "headline": "She Exposed The CEO Live",
                    "primary_text": "One red tablet. Forty million missing. Tap to see who signed.",
                    "cta": "Watch Ep 1",
                    "hashtags": ["#microdrama", "#thriller"],
                }
            )
        return json.dumps({})

    return handle


def test_run_pipeline_records_all_seven_stages_and_rejects_bad_improve(
    synthetic_show_dir: Path,
) -> None:
    fake = FakeLLM(handler=_make_handler())  # type: ignore[arg-type]
    res = run_pipeline(synthetic_show_dir, Settings(), fake)
    stage_names = [s.stage for s in res.metrics.stages]
    assert stage_names == [
        "parse",
        "score",
        "propose",
        "check_repair",
        "rank_judge",
        "improve",
        "ad_copy",
    ]
    assert len(res.promos) == 5
    assert any(not imp.accepted for imp in res.improvements)
    assert res.manifest.run_id == res.run_id
