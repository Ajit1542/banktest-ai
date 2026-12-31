
import re

from ai.requirement_engine.schemas import Requirement, TestScenario


class ScenarioSemanticError(Exception):
    """Raised when generated scenarios violate known business rules."""


def _normalize(text: str) -> str:
    return re.sub(r"[^a-z0-9\s]", " ", text.lower())


def validate_scenario_semantics(
    requirement: Requirement,
    scenarios: list[TestScenario]
) -> list[TestScenario]:
    """
    Validate known sufficient-balance scenario rules.

    This is a targeted rule-based check, not a general
    natural-language correctness guarantee.
    """

    requirement_text = _normalize(
        f"{requirement.title} {requirement.description}"
    )

    is_sufficient_balance = (
        "sufficient balance" in requirement_text
        or "insufficient balance" in requirement_text
        or (
            "sender" in requirement_text
            and "balance" in requirement_text
            and "transfer" in requirement_text
        )
    )

    if not is_sufficient_balance:
        return scenarios

    scenario_map = {
        scenario.scenario_type: _normalize(scenario.scenario)
        for scenario in scenarios
    }

    positive = scenario_map["positive"]
    negative = scenario_map["negative"]
    boundary = scenario_map["boundary"]

    # Reject insufficient-balance language in a positive scenario.
    if any(term in positive for term in (
        "insufficient balance",
        "not enough balance",
        "less than",
        "exceeds available balance"
    )):
        raise ScenarioSemanticError(
            "Positive scenario must not describe insufficient funds."
        )

    if not any(term in positive for term in (
        "more than",
        "greater than",
        "sufficient balance",
        "enough balance",
        "balance exceeds"
    )):
        raise ScenarioSemanticError(
            "Positive scenario must describe sufficient funds."
        )

    if not any(term in negative for term in (
        "insufficient balance", "less than",
        "exceeds available balance", "not enough balance"
    )):
        raise ScenarioSemanticError(
            "Negative scenario must describe insufficient funds."
        )

    if not any(term in boundary for term in (
        "exactly equals", "exactly equal",
        "equal to", "balance matches"
    )):
        raise ScenarioSemanticError(
            "Boundary scenario must describe an exact balance match."
        )

    if not any(term in boundary for term in (
        "succeed", "successful", "accepted", "allow"
    )):
        raise ScenarioSemanticError(
            "Exact-balance boundary scenario must allow the transfer."
        )

    if any(term in boundary for term in (
        "overflow", "insufficient funds", "reject", "fail"
    )):
        raise ScenarioSemanticError(
            "Exact-balance boundary scenario must not describe "
            "an unsupported failure."
        )

    return scenarios
