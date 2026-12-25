from pathlib import Path

from promo_finder.ingest.parser import beat_lookup, fmt, parse_show, to_seconds


def test_timestamp_roundtrip() -> None:
    assert to_seconds("01:47.40") == 107.4
    assert fmt(107.4) == "01:47.40"


def test_parse_synthetic_show_returns_five_episodes(synthetic_show_dir: Path) -> None:
    eps = parse_show(synthetic_show_dir)
    assert len(eps) == 5
    assert [e.number for e in eps] == [1, 2, 3, 4, 5]
    lookup = beat_lookup(eps)
    assert "E01-B001" in lookup
    assert all(e.duration >= 30.0 for e in eps)
