
import json
import pytest

from ai.llm.response_parser import (
    parse_scenarios,
    LLMResponseValidationError
)


def valid_response():
    return {
        "scenarios": [
            {
                "requirement_id": "FR-003",
                "scenario_id": "SC-001",
                "scenario_type": "positive",
                "scenario": "Balance is greater than transfer amount."
            },
            {
                "requirement_id": "FR-003",
                "scenario_id": "SC-002",
                "scenario_type": "negative",
                "scenario": "Balance is less than transfer amount."
            },
            {
                "requirement_id": "FR-003",
                "scenario_id": "SC-003",
                "scenario_type": "boundary",
                "scenario": "Balance equals transfer amount."
            }
        ]
    }


def test_parse_valid_scenarios():
    response = json.dumps(valid_response())

    scenarios = parse_scenarios(response, "FR-003")

    assert len(scenarios) == 3
    assert {s.scenario_type for s in scenarios} == {
        "positive", "negative", "boundary"
    }


def test_parse_markdown_json_response():
    response = "```json\n" + json.dumps(valid_response()) + "\n```"

    scenarios = parse_scenarios(response, "FR-003")

    assert len(scenarios) == 3


def test_reject_invalid_json():
    with pytest.raises(LLMResponseValidationError):
        parse_scenarios("{invalid json}", "FR-003")


def test_reject_empty_response():
    with pytest.raises(LLMResponseValidationError):
        parse_scenarios("", "FR-003")


def test_reject_wrong_requirement_id():
    data = valid_response()
    data["scenarios"][0]["requirement_id"] = "FR-004"

    with pytest.raises(LLMResponseValidationError):
        parse_scenarios(json.dumps(data), "FR-003")


def test_reject_missing_scenario_type():
    data = valid_response()
    del data["scenarios"][0]["scenario_type"]

    with pytest.raises(LLMResponseValidationError):
        parse_scenarios(json.dumps(data), "FR-003")


def test_reject_missing_scenario_type_category():
    data = valid_response()
    data["scenarios"][2]["scenario_type"] = "positive"

    with pytest.raises(LLMResponseValidationError):
        parse_scenarios(json.dumps(data), "FR-003")


def test_reject_duplicate_scenario_ids():
    data = valid_response()
    data["scenarios"][1]["scenario_id"] = "SC-001"

    with pytest.raises(LLMResponseValidationError):
        parse_scenarios(json.dumps(data), "FR-003")


def test_reject_wrong_scenario_count():
    data = valid_response()
    data["scenarios"].pop()

    with pytest.raises(LLMResponseValidationError):
        parse_scenarios(json.dumps(data), "FR-003")


def test_reject_non_object_response():
    with pytest.raises(LLMResponseValidationError):
        parse_scenarios(json.dumps(["invalid"]), "FR-003")
