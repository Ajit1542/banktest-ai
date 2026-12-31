
import pytest
from unittest.mock import patch

from ai.llm.scenario_evaluator import (
    ScenarioEvaluationError,
    parse_evaluation_response,
    evaluate_scenario,
)
from ai.requirement_engine.schemas import Requirement, TestScenario


VALID_RESPONSE = """
{
    "requirement_relevance": 90,
    "business_rule_alignment": 85,
    "scenario_type_correctness": 95,
    "has_logical_contradiction": false,
    "issues": [],
    "explanation": "The scenario correctly tests sufficient balance."
}
"""


@pytest.fixture
def requirement():
    return Requirement(
        requirement_id="FR-003",
        title="Sufficient Balance",
        description="The sender must have sufficient balance to complete a transfer.",
    )


@pytest.fixture
def scenario():
    return TestScenario(
        scenario_id="SC-FR-003-001",
        requirement_id="FR-003",
        scenario_type="positive",
        scenario="The sender has sufficient funds and the transfer succeeds.",
    )


def test_parse_valid_evaluation_response():
    result = parse_evaluation_response(VALID_RESPONSE)

    assert result.requirement_relevance == 90
    assert result.business_rule_alignment == 85
    assert result.scenario_type_correctness == 95
    assert result.has_logical_contradiction is False


def test_parse_markdown_fenced_response():
    response = f"```json\n{VALID_RESPONSE}\n```"

    result = parse_evaluation_response(response)

    assert result.requirement_relevance == 90


def test_parse_invalid_json():
    with pytest.raises(ScenarioEvaluationError):
        parse_evaluation_response("{invalid json}")


def test_parse_missing_required_field():
    response = """
    {
        "requirement_relevance": 90,
        "business_rule_alignment": 85,
        "has_logical_contradiction": false,
        "issues": [],
        "explanation": "Valid response."
    }
    """

    with pytest.raises(ScenarioEvaluationError):
        parse_evaluation_response(response)


def test_parse_score_above_100():
    response = VALID_RESPONSE.replace(
        '"requirement_relevance": 90',
        '"requirement_relevance": 120',
    )

    with pytest.raises(ScenarioEvaluationError):
        parse_evaluation_response(response)


def test_parse_contradiction_response():
    response = VALID_RESPONSE.replace(
        '"has_logical_contradiction": false',
        '"has_logical_contradiction": true',
    ).replace(
        '"issues": []',
        '"issues": ["Scenario contradicts the requirement."]',
    )

    result = parse_evaluation_response(response)

    assert result.has_logical_contradiction is True
    assert len(result.issues) == 1


@patch("ai.llm.scenario_evaluator.generate_response")
def test_evaluate_scenario_success(
    mock_generate,
    requirement,
    scenario,
):
    mock_generate.return_value = VALID_RESPONSE

    result = evaluate_scenario(requirement, scenario)

    assert result.requirement_relevance == 90
    mock_generate.assert_called_once()


@patch("ai.llm.scenario_evaluator.generate_response")
def test_evaluate_scenario_ollama_failure(
    mock_generate,
    requirement,
    scenario,
):
    mock_generate.side_effect = RuntimeError("Ollama unavailable")

    with pytest.raises(ScenarioEvaluationError):
        evaluate_scenario(requirement, scenario)

@patch("ai.llm.scenario_evaluator.generate_response")
def test_evaluator_detects_deterministic_rule_violation(
    mock_generate,
    requirement,
):
    from ai.requirement_engine.schemas import TestScenario

    scenario = TestScenario(
        scenario_id="SC-FR-003-TEST",
        requirement_id="FR-003",
        scenario_type="positive",
        scenario=(
            "The sender has insufficient funds, "
            "but the transfer succeeds successfully."
        ),
    )

    rules = [
        {
            "rule_id": "BR-003",
            "content": (
                "If the sender has insufficient balance, "
                "the transfer must be rejected."
            ),
        }
    ]

    # Deliberately return high LLM scores.
    mock_generate.return_value = VALID_RESPONSE

    result = evaluate_scenario(
        requirement,
        scenario,
        retrieved_rules=rules,
    )

    assert result.requirement_relevance == 90
    assert result.has_logical_contradiction is False
    assert result.is_rule_compliant is False
    assert len(result.rule_violations) == 1