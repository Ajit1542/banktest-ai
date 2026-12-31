
from typing import Literal

from pydantic import BaseModel, Field, field_validator, model_validator


class Requirement(BaseModel):
    requirement_id: str = Field(..., description="Unique requirement ID")
    title: str = Field(..., description="Requirement title")
    description: str = Field(..., description="Requirement description")

    @field_validator("requirement_id", "title", "description")
    @classmethod
    def validate_non_empty(cls, value):
        value = value.strip()
        if not value:
            raise ValueError("Field cannot be empty")
        return value


class TestScenario(BaseModel):
    __test__ = False
    requirement_id: str
    scenario_id: str
    scenario_type: Literal["positive", "negative", "boundary"]
    scenario: str


class CoverageSummary(BaseModel):
    total_requirements: int = Field(ge=0)
    covered_requirements: int = Field(ge=0)
    uncovered_requirements: int = Field(ge=0)
    coverage_percentage: float = Field(ge=0, le=100)

    @model_validator(mode="after")
    def validate_coverage(self):
        if self.covered_requirements + self.uncovered_requirements != self.total_requirements:
            raise ValueError("Covered and uncovered requirements must equal total requirements")
        expected_percentage = (
            self.covered_requirements / self.total_requirements * 100
            if self.total_requirements > 0
            else 0.0
        )
        if abs(self.coverage_percentage - expected_percentage) > 0.01:
            raise ValueError("Coverage percentage does not match requirement counts")
        return self


class RequirementAnalysisResult(BaseModel):
    requirements: list[Requirement]
    scenarios: list[TestScenario]
    uncovered_requirements: list[Requirement]
    coverage_summary: CoverageSummary


class TestCase(BaseModel):
    __test__ = False

    test_case_id: str
    requirement_id: str
    scenario_id: str
    title: str
    description: str

    preconditions: list[str] = Field(default_factory=list)
    test_data: dict = Field(default_factory=dict)
    steps: list[str]
    expected_result: str

    priority: Literal["low", "medium", "high"] = "medium"

    # Human approval status
    status: Literal["pending", "approved", "rejected"] = "pending"

    # Execution status
    execution_status: Literal[
        "not_run", "passed", "failed", "blocked"
    ] = "not_run"


class TestGenerationRequest(BaseModel):
    __test__ = False
    file_path: str | None = None
class TestGenerationResult(BaseModel):
    __test__ = False
    analysis: RequirementAnalysisResult
    test_cases: list[TestCase]
    total_test_cases: int = Field(ge=0)