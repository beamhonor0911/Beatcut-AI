from pathlib import Path

from promo_finder.ingest.parser import beat_lookup, parse_show
from promo_finder.pipeline.clips import check_promo, duration, make_segment


def test_valid_clip_passes_checks(synthetic_show_dir: Path) -> None:
    eps = parse_show(synthetic_show_dir)
    by_num = {e.number: e for e in eps}
    lookup = beat_lookup(eps)
    ep1 = by_num[1]
    seg = make_segment(by_num, lookup, ep1.beats[0].id, ep1.beats[-1].id)
    promo = {
        "segments": [seg],
        "hook_beat": ep1.beats[0].id,
        "cliffhanger_beat": ep1.beats[-1].id,
        "duration": duration([seg]),
    }
    assert check_promo(by_num, lookup, promo) == []


def test_too_short_clip_flagged(synthetic_show_dir: Path) -> None:
    eps = parse_show(synthetic_show_dir)
    by_num = {e.number: e for e in eps}
    lookup = beat_lookup(eps)
    ep1 = by_num[1]
    seg = make_segment(by_num, lookup, ep1.beats[0].id, ep1.beats[1].id)
    promo = {
        "segments": [seg],
        "hook_beat": ep1.beats[0].id,
        "cliffhanger_beat": ep1.beats[1].id,
        "duration": duration([seg]),
    }
    problems = check_promo(by_num, lookup, promo)
    assert any("short" in p.lower() for p in problems)
