
import pytest

from ai.llm.semantic_validator import (
    validate_scenario_semantics,
    ScenarioSemanticError
)
from ai.requirement_engine.schemas import Requirement, TestScenario


@pytest.fixture
def requirement():
    return Requirement(
        requirement_id="FR-003",
        title="Sufficient Balance Validation",
        description=(
            "The system must verify that the sender account "
            "has sufficient balance before processing a fund transfer."
        )
    )


@pytest.fixture
def valid_scenarios():
    return [
        TestScenario(
            requirement_id="FR-003",
            scenario_id="SC-001",
            scenario_type="positive",
            scenario=(
                "Sender balance is greater than the transfer amount. "
                "The transfer succeeds."
            )
        ),
        TestScenario(
            requirement_id="FR-003",
            scenario_id="SC-002",
            scenario_type="negative",
            scenario=(
                "Sender has insufficient balance. "
                "The transfer is rejected."
            )
        ),
        TestScenario(
            requirement_id="FR-003",
            scenario_id="SC-003",
            scenario_type="boundary",
            scenario=(
                "Sender balance is exactly equal to the transfer amount. "
                "The transfer is accepted."
            )
        )
    ]


def test_accept_valid_scenarios(requirement, valid_scenarios):
    result = validate_scenario_semantics(
        requirement, valid_scenarios
    )

    assert len(result) == 3


def test_reject_invalid_positive_scenario(requirement, valid_scenarios):
    valid_scenarios[0].scenario = (
        "Sender has insufficient balance and transfer is rejected."
    )

    with pytest.raises(ScenarioSemanticError):
        validate_scenario_semantics(requirement, valid_scenarios)


def test_reject_invalid_negative_scenario(requirement, valid_scenarios):
    valid_scenarios[1].scenario = (
        "Sender balance is greater than transfer amount."
    )

    with pytest.raises(ScenarioSemanticError):
        validate_scenario_semantics(requirement, valid_scenarios)


def test_reject_invalid_boundary_scenario(requirement, valid_scenarios):
    valid_scenarios[2].scenario = (
        "Sender balance is exactly equal to transfer amount. "
        "The transfer fails due to overflow."
    )

    with pytest.raises(ScenarioSemanticError):
        validate_scenario_semantics(requirement, valid_scenarios)

def test_accepts_negative_scenario_with_negated_sufficient_balance():
    requirement = Requirement(
        requirement_id="FR-003",
        title="Sufficient Balance",
        description="The sender must have sufficient balance before transferring funds.",
    )

    scenarios = [
        TestScenario(
            requirement_id="FR-003",
            scenario_id="SC-FR-003-001",
            scenario_type="positive",
            scenario="The sender has sufficient balance to complete the transfer.",
        ),
        TestScenario(
            requirement_id="FR-003",
            scenario_id="SC-FR-003-002",
            scenario_type="negative",
            scenario="The sender does not have sufficient balance to complete the transfer.",
        ),
        TestScenario(
            requirement_id="FR-003",
            scenario_id="SC-FR-003-003",
            scenario_type="boundary",
            scenario="The sender has exactly equals the amount required to successful transfer.",
        ),
    ]

    result = validate_scenario_semantics(requirement, scenarios)

    assert len(result) == 3