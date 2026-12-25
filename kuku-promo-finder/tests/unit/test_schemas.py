import json

import pytest
from pydantic import ValidationError

from promo_finder.domain.schemas import AdCopy, JudgeOut, ProposedPromo
from promo_finder.llm.base import StructuredOutputError, complete_structured
from promo_finder.llm.fake import FakeLLM


def test_fenced_json_parsed_cleanly() -> None:
    payload = {
        "segments": [{"start_beat": "E01-B001", "end_beat": "E01-B008"}],
        "hook_beat": "E01-B001",
        "cliffhanger_beat": "E01-B008",
        "hook": "Mic shriek stops the room.",
        "cliffhanger": "She reveals a brass key.",
        "why": "High stakes opener.",
    }
    fake = FakeLLM(responses=[f"Sure! Here is the JSON:\n```json\n{json.dumps(payload)}\n```"])
    out, resp = complete_structured(fake, ProposedPromo, "sys", "usr")
    assert out.hook_beat == "E01-B001"
    assert resp.attempts == 1


def test_missing_key_triggers_one_repair_round() -> None:
    bad = json.dumps({"segments": [{"start_beat": "E01-B001", "end_beat": "E01-B008"}]})
    good = json.dumps(
        {
            "segments": [{"start_beat": "E01-B001", "end_beat": "E01-B008"}],
            "hook_beat": "E01-B001",
            "cliffhanger_beat": "E01-B008",
            "hook": "Slaps tablet on podium.",
            "cliffhanger": "Pulls out the safe key.",
            "why": "Immediate confrontation.",
        }
    )
    fake = FakeLLM(responses=[bad, good])
    out, resp = complete_structured(fake, ProposedPromo, "sys", "usr")
    assert out.cliffhanger_beat == "E01-B008"
    assert resp.attempts == 2


def test_out_of_range_score_rejected_then_raises() -> None:
    bad = json.dumps(
        {
            "ratings": [
                {
                    "id": "P001",
                    "hook_score": 15,
                    "cliffhanger_score": 8,
                    "standalone_score": 7,
                    "resolved_inside": False,
                    "angle": "secret & reveal",
                    "spoiler_risk": "low",
                    "ad_angle": "Auditor exposes CEO",
                    "verdict": "post",
                }
            ]
        }
    )
    fake = FakeLLM(responses=[bad, bad])
    with pytest.raises(StructuredOutputError) as exc_info:
        complete_structured(fake, JudgeOut, "sys", "usr")
    assert exc_info.value.raw_reply == bad


def test_ad_copy_rejects_links() -> None:
    with pytest.raises(ValidationError, match="links"):
        AdCopy(
            promo_id="P001",
            headline="Check https://example.com",
            primary_text="Watch now!",
            cta="Watch Ep 1",
            hashtags=["#drama"],
        )
