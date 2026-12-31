from pydantic import BaseModel, Field
from typing import Literal


class EmbeddingScore(BaseModel):
    requirement_similarity: float = Field(ge=-1.0, le=1.0)
    business_rule_similarity: float | None = Field(
        default=None,
        ge=-1.0,
        le=1.0,
    )
    embedding_score: float = Field(ge=0.0, le=100.0)


class ScenarioEvaluation(BaseModel):
    requirement_relevance: float = Field(ge=0.0, le=100.0)
    business_rule_alignment: float = Field(ge=0.0, le=100.0)
    scenario_type_correctness: float = Field(ge=0.0, le=100.0)

    has_logical_contradiction: bool
    issues: list[str] = Field(default_factory=list)

    rule_violations: list[str] = Field(default_factory=list)
    is_rule_compliant: bool = True
    explanation: str


class RankedScenario(BaseModel):
    scenario_id: str
    requirement_id: str
    scenario_type: Literal["positive", "negative", "boundary"]
    scenario: str

    # Embedding score
    embedding_score: float = Field(ge=0.0, le=100.0)

    # Individual LLM scores
    requirement_relevance: float = Field(ge=0.0, le=100.0)
    business_rule_alignment: float = Field(ge=0.0, le=100.0)
    scenario_type_correctness: float = Field(ge=0.0, le=100.0)

    # Combined scores
    llm_score: float = Field(ge=0.0, le=100.0)
    final_score: float = Field(ge=0.0, le=100.0)

    # Validation results
    has_logical_contradiction: bool
    is_rule_compliant: bool
    rule_violations: list[str] = Field(default_factory=list)
    issues: list[str] = Field(default_factory=list)

    # Ranking
    rank: int = Field(ge=1)
    status: Literal["accepted", "review", "rejected"]
    explanation: str