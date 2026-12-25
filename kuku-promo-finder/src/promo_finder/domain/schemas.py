"""Pydantic I/O contracts for every LLM stage.

JSON examples in prompts can be generated straight from these models via
``model_json_schema()`` so prompts and validators never drift apart.
"""

from __future__ import annotations

from typing import Annotated, Literal

from pydantic import BaseModel, Field, field_validator

BeatId = Annotated[str, Field(pattern=r"^E\d{2}-B\d{3}$")]
Score = Annotated[int, Field(ge=1, le=10)]
RubricScore = Annotated[int, Field(ge=1, le=5)]
Angle = Literal[
    "betrayal & humiliation",
    "revenge & comeback",
    "danger & violence",
    "secret & reveal",
    "romance & desire",
    "family cruelty",
    "mystery & threat",
]
SpoilerRisk = Literal["low", "medium", "high"]
Verdict = Literal["post", "maybe", "skip"]


class SegmentRef(BaseModel):
    start_beat: BeatId
    end_beat: BeatId


class ProposedPromo(BaseModel):
    segments: list[SegmentRef] = Field(min_length=1, max_length=3)
    hook_beat: BeatId
    cliffhanger_beat: BeatId
    hook: str = Field(max_length=120)
    cliffhanger: str = Field(max_length=120)
    why: str = Field(max_length=240)


class ProposerOut(BaseModel):
    promos: list[ProposedPromo] = Field(max_length=3)


class ClipRating(BaseModel):
    id: str
    hook_score: Score
    cliffhanger_score: Score
    standalone_score: Score
    resolved_inside: bool
    angle: Angle
    spoiler_risk: SpoilerRisk
    ad_angle: str = Field(max_length=80)
    confusing: str = ""
    verdict: Verdict


class JudgeOut(BaseModel):
    ratings: list[ClipRating]


class ImprovedClip(BaseModel):
    promo_id: str
    weaknesses: list[str] = Field(max_length=5)
    segments: list[SegmentRef] = Field(min_length=1, max_length=3)
    change_summary: str = Field(max_length=300)


class AdCopy(BaseModel):
    promo_id: str
    headline: str = Field(max_length=60)
    primary_text: str = Field(max_length=220)
    cta: str = Field(max_length=30)
    hashtags: list[str] = Field(max_length=5)

    @field_validator("primary_text", "headline")
    @classmethod
    def no_links(cls, v: str) -> str:
        if "http" in v.lower():
            raise ValueError("ad copy must not contain links")
        return v


class CriterionJudgment(BaseModel):
    evidence: str = Field(min_length=1, max_length=280)
    score: RubricScore


class JudgeVerdict(BaseModel):
    case_id: str
    hook_strength: CriterionJudgment
    clarity: CriterionJudgment
    cliffhanger: CriterionJudgment
    cta: CriterionJudgment | None = None
    tone: CriterionJudgment | None = None


class PairwiseVerdict(BaseModel):
    winner: Literal["A", "B", "tie"]
    reason: str = Field(min_length=1, max_length=280)
