
import pytest

from ai.requirement_engine.schemas import Requirement, TestScenario
from ai.requirement_engine.scenario_rule_validator import (
    validate_scenario_rules,
)


@pytest.fixture
def requirement():
    return Requirement(
        requirement_id="FR-003",
        title="Sufficient Balance",
        description="The sender must have sufficient balance to complete a fund transfer.",
    )


@pytest.fixture
def business_rules():
    return [
        {
            "rule_id": "BR-003",
            "content": (
                "If the sender has insufficient balance, "
                "the transfer must be rejected."
            ),
        }
    ]


def create_scenario(text, scenario_type="negative"):
    return TestScenario(
        scenario_id="SC-FR-003-TEST",
        requirement_id="FR-003",
        scenario_type=scenario_type,
        scenario=text,
    )


def test_detects_insufficient_funds_with_successful_transfer(
    requirement,
    business_rules,
):
    scenario = create_scenario(
        "The sender has insufficient funds, but the transfer succeeds successfully.",
        "positive",
    )

    issues = validate_scenario_rules(
        requirement, scenario, business_rules
    )

    assert len(issues) == 1


def test_accepts_insufficient_funds_with_rejected_transfer(
    requirement,
    business_rules,
):
    scenario = create_scenario(
        "The sender has insufficient funds, so the transfer is rejected."
    )

    issues = validate_scenario_rules(
        requirement, scenario, business_rules
    )

    assert issues == []


def test_ignores_unrelated_requirement():
    unrelated_requirement = Requirement(
        requirement_id="FR-006",
        title="Transaction Record",
        description="The system must record completed transactions.",
    )

    scenario = create_scenario(
        "The sender has insufficient funds, but the transfer succeeds.",
        "positive",
    )

    issues = validate_scenario_rules(
        unrelated_requirement,
        scenario,
        [{"content": "The transfer must be rejected."}],
    )

    assert issues == []
