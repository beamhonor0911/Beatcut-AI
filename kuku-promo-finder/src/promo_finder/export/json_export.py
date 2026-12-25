"""JSON export round-tripping through RunResult.model_validate_json."""

from __future__ import annotations

from promo_finder.domain.models import RunResult


def export_json(result: RunResult) -> str:
    return result.model_dump_json(indent=2)
