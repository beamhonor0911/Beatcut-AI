"""Golden evaluation case schema and JSONL loader."""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any, Literal

from pydantic import BaseModel, Field


class EvalCase(BaseModel):
    id: str
    episode_ref: str
    input_clip: str
    duration_s: float = Field(gt=0)
    tags: list[str] = Field(default_factory=list)
    category: Literal["strong", "weak", "adversarial"]
    human_scores: dict[str, int] | None = None
    expect: dict[str, Any] = Field(default_factory=dict)


def load_cases(path: Path) -> list[EvalCase]:
    cases: list[EvalCase] = []
    for line in path.read_text(encoding="utf-8").splitlines():
        raw = line.strip()
        if not raw:
            continue
        cases.append(EvalCase.model_validate(json.loads(raw)))
    return cases
