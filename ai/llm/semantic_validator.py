
import re

from ai.requirement_engine.schemas import Requirement, TestScenario


class ScenarioSemanticError(Exception):
    """Raised when generated scenarios violate known business rules."""


def _normalize(text: str) -> str:
    return re.sub(r"[^a-z0-9\s]", " ", text.lower())


def _is_sufficient_balance_requirement(
    requirement: Requirement,
) -> bool:
    """
    Identify sufficient-balance requirements without confusing
    them with balance-update requirements.
    """

    title = _normalize(requirement.title)
    description = _normalize(requirement.description)

    # Balance update is a separate business responsibility.
    if "balance update" in title:
        return False

    requirement_text = f"{title} {description}"

    indicators = (
        "sufficient balance",
        "insufficient balance",
        "available balance",
        "sufficient funds",
        "insufficient funds",
        "enough funds",
        "not enough funds",
    )

    return any(
        indicator in requirement_text
        for indicator in indicators
    )

def _extract_balance_and_transfer_amount(scenario: str):
    balance_match = re.search(
        r"balance\s+of\s+\$?([\d,]+)",
        scenario,
        re.IGNORECASE,
    )

    transfer_match = re.search(
        r"transfer\s+\$?([\d,]+)",
        scenario,
        re.IGNORECASE,
    )

    if not balance_match or not transfer_match:
        return None

    balance = int(balance_match.group(1).replace(",", ""))
    transfer_amount = int(transfer_match.group(1).replace(",", ""))

    return balance, transfer_amount

def validate_scenario_semantics(
    requirement: Requirement,
    scenarios: list[TestScenario],
) -> list[TestScenario]:
    """
    Validate targeted sufficient-balance business rules.

    This is a targeted rule-based check, not a general
    natural-language correctness guarantee.
    """

    if not _is_sufficient_balance_requirement(requirement):
        return scenarios

    scenario_map = {
        scenario.scenario_type: _normalize(scenario.scenario)
        for scenario in scenarios
    }

    scenario_objects = {
        scenario.scenario_type: scenario
        for scenario in scenarios
    }

    numeric_results = {
        scenario_type: _extract_balance_and_transfer_amount(
            scenario.scenario
        )
        for scenario_type, scenario in scenario_objects.items()
    }

    # Use numeric validation when all three scenarios provide explicit amounts.
    if all(value is not None for value in numeric_results.values()):
        positive_balance, positive_transfer = numeric_results["positive"]
        negative_balance, negative_transfer = numeric_results["negative"]
        boundary_balance, boundary_transfer = numeric_results["boundary"]

        if positive_balance <= positive_transfer:
            raise ScenarioSemanticError(
                "Positive scenario must have balance greater than transfer amount."
            )

        if negative_balance >= negative_transfer:
            raise ScenarioSemanticError(
                "Negative scenario must have balance less than transfer amount."
            )

        if boundary_balance != boundary_transfer:
            raise ScenarioSemanticError(
                "Boundary scenario must have balance equal to transfer amount."
            )
        
    required_types = {"positive", "negative", "boundary"}

    if set(scenario_map) != required_types:
        raise ScenarioSemanticError(
            "Expected exactly one positive, negative, "
            "and boundary scenario."
        )

    positive = scenario_map["positive"]
    negative = scenario_map["negative"]
    boundary = scenario_map["boundary"]

    # Positive: sender has sufficient funds.
    if any(term in positive for term in (
        "insufficient balance",
        "insufficient funds",
        "not enough funds",
        "less than",
    )):
        raise ScenarioSemanticError(
            "Positive scenario must not describe insufficient funds."
        )

    if not any(term in positive for term in (
        "sufficient balance",
        "sufficient funds",
        "enough funds",
        "greater than",
        "more than",
    )):
        raise ScenarioSemanticError(
            "Positive scenario must describe sufficient funds."
        )

    # Negative: sender has insufficient funds.
    negative_indicators = (
        "insufficient balance",
        "insufficient funds",
        "not enough funds",
        "not enough balance",
        "does not have sufficient balance",
        "doesn't have sufficient balance",
        "does not have sufficient funds",
        "doesn't have sufficient funds",
        "less than the transfer amount",
        "less than the amount required",
    )
    if not any(term in negative for term in negative_indicators):
        raise ScenarioSemanticError(
            "Negative scenario must describe insufficient funds."
        )

    # Boundary: sender balance equals transfer amount.
    if not any(term in boundary for term in (
        "exactly equals",
        "exactly equal",
        "equal to",
        "balance matches",
    )):
        raise ScenarioSemanticError(
            "Boundary scenario must describe an exact balance match."
        )

    if not any(term in boundary for term in (
        "succeed",
        "successful",
        "accepted",
        "allow",
    )):
        raise ScenarioSemanticError(
            "Exact-balance boundary scenario must allow the transfer."
        )

    if any(term in boundary for term in (
        "overflow",
        "insufficient funds",
        "reject",
        "fail",
    )):
        raise ScenarioSemanticError(
            "Exact-balance boundary scenario must not describe "
            "an unsupported failure."
        )

    return scenarios
