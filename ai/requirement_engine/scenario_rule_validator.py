
import re

from ai.requirement_engine.schemas import Requirement, TestScenario


class ScenarioRuleValidationError(Exception):
    """Raised when deterministic scenario validation fails."""


def _normalize(text: str) -> str:
    return re.sub(r"\s+", " ", text.lower()).strip()


def validate_scenario_rules(
    requirement: Requirement,
    scenario: TestScenario,
    retrieved_rules: list[dict] | None = None,
) -> list[str]:
    """
    Detect known contradictions between scenario outcomes
    and the requirement's supporting business rules.

    Returns a list of detected issues.
    """

    issues = []

    requirement_text = _normalize(
        f"{requirement.title} {requirement.description}"
    )
    scenario_text = _normalize(scenario.scenario)

    rules_text = _normalize(
        " ".join(
            rule.get("content", "")
            for rule in (retrieved_rules or [])
        )
    )

    sufficient_balance_context = (
        "sufficient balance" in requirement_text
        or "sufficient funds" in requirement_text
        or "insufficient balance" in requirement_text
        or "insufficient funds" in requirement_text
    )

    if not sufficient_balance_context:
        return issues

    has_insufficient_funds = any(
        phrase in scenario_text
        for phrase in (
            "insufficient funds",
            "insufficient balance",
            "not enough funds",
            "does not have sufficient funds",
            "does not have sufficient balance",
            "less than the transfer amount",
        )
    )

    has_successful_transfer = any(
        phrase in scenario_text
        for phrase in (
            "transfer succeeds",
            "transfer is successful",
            "transfer completed successfully",
            "transfer succeeds successfully",
        )
    )

    rule_requires_rejection = (
        "must be rejected" in rules_text
        or "transfer must fail" in rules_text
        or "must reject" in rules_text
    )

    if (
        has_insufficient_funds
        and has_successful_transfer
        and rule_requires_rejection
    ):
        issues.append(
            "Insufficient funds cannot result in a successful transfer "
            "under the supplied business rule."
        )

    return issues
