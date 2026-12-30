import pytest
from pydantic import ValidationError

from ai.requirement_engine.schemas import (
    CoverageSummary,
    Requirement,
    RequirementAnalysisResult,
    TestCase,
    TestScenario,
)


def test_valid_requirement_is_accepted():
    req = Requirement(
        requirement_id="  REQ-01  ",
        title="Open Account",
        description="User can open a savings account with a non-negative balance.",
    )

    assert req.requirement_id == "REQ-01"
    assert req.title == "Open Account"
    assert req.description.startswith("User can open")


@pytest.mark.parametrize("empty_title", ["", "   ", "\t\n"])
def test_empty_requirement_title_is_rejected(empty_title):
    with pytest.raises(ValidationError, match="Field cannot be empty"):
        Requirement(
            requirement_id="REQ-01",
            title=empty_title,
            description="Valid description.",
        )


@pytest.mark.parametrize("invalid_type", ["smoke", "edge", "POSITIVE", ""])
def test_invalid_scenario_type_is_rejected(invalid_type):
    with pytest.raises(ValidationError) as exc_info:
        TestScenario(
            requirement_id="REQ-01",
            scenario_id="SCN-01",
            scenario_type=invalid_type,  # type: ignore[arg-type]
            scenario="Transfer fails when balance is insufficient.",
        )

    assert "scenario_type" in str(exc_info.value)


def test_inconsistent_coverage_totals_are_rejected():
    with pytest.raises(ValidationError, match="must equal total requirements"):
        CoverageSummary(
            total_requirements=5,
            covered_requirements=3,
            uncovered_requirements=1,
            coverage_percentage=60.0,
        )


def test_valid_analysis_result_is_accepted():
    req_1 = Requirement(
        requirement_id="REQ-01",
        title="Transfer Funds",
        description="Transfer money between accounts.",
    )
    req_2 = Requirement(
        requirement_id="REQ-02",
        title="Close Account",
        description="Close an account with zero balance.",
    )
    scenario = TestScenario(
        requirement_id="REQ-01",
        scenario_id="REQ-01-SCN-01",
        scenario_type="positive",
        scenario="Valid transfer succeeds.",
    )
    summary = CoverageSummary(
        total_requirements=2,
        covered_requirements=1,
        uncovered_requirements=1,
        coverage_percentage=50.0,
    )

    result = RequirementAnalysisResult(
        requirements=[req_1, req_2],
        scenarios=[scenario],
        uncovered_requirements=[req_2],
        coverage_summary=summary,
    )

    assert len(result.requirements) == 2
    assert result.coverage_summary.coverage_percentage == 50.0
    assert [r.requirement_id for r in result.uncovered_requirements] == ["REQ-02"]


def test_test_case_defaults_and_literals():
    tc = TestCase(
        test_case_id="TC-01",
        requirement_id="REQ-01",
        scenario_id="REQ-01-SCN-01",
        title="Positive transfer",
        description="Verify funds move between valid accounts.",
        steps=["Submit transfer request", "Verify updated balances"],
        expected_result="Both balances reflect the transfer.",
    )

    assert tc.preconditions == []
    assert tc.test_data == {}
    assert tc.priority == "medium"
    assert tc.status == "pending"
