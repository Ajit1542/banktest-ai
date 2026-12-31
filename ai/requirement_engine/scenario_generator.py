import re

from ai.requirement_engine.schemas import TestScenario, Requirement


POSITIVE_KEYWORDS = [
    "valid",
    "sufficient",
    "successful",
    "exist",
    "greater than zero",
]

NEGATIVE_KEYWORDS = [
    "invalid",
    "insufficient",
    "must be rejected",
    "does not exist",
    "negative",
    "same account",
]

BOUNDARY_KEYWORDS = [
    "greater than zero",
    "equal to",
    "maximum",
    "minimum",
    "limit",
]

SCENARIO_TEMPLATES = {
    "positive": "Verify successful {}",
    "negative": "Verify rejection for {}",
    "boundary": "Verify boundary conditions for {}",
}


def _normalize(text: str) -> str:
    text = re.sub(r"[^a-z0-9\s]+", " ", (text or "").lower())
    return re.sub(r"\s+", " ", text).strip()


def _has_keyword(text: str, keyword: str) -> bool:
    return re.search(rf"\b{re.escape(keyword)}\b", text) is not None


def _contains_any_keyword(text: str, keywords: list[str]) -> bool:
    return any(_has_keyword(text, keyword) for keyword in keywords)


def identify_scenario_types(description: str) -> list[str]:
    normalized = _normalize(description)

    if not normalized:
        return []

    scenario_types = []

    has_does_not_exist = _has_keyword(normalized, "does not exist")

    for keyword in POSITIVE_KEYWORDS:
        if keyword == "exist" and has_does_not_exist:
            continue

        if _has_keyword(normalized, keyword):
            scenario_types.append("positive")
            break

    if _contains_any_keyword(normalized, NEGATIVE_KEYWORDS):
        scenario_types.append("negative")

    if _contains_any_keyword(normalized, BOUNDARY_KEYWORDS):
        scenario_types.append("boundary")

    return scenario_types


def _get_banking_scenarios(req: Requirement) -> list[tuple[str, str]]:
    """
    Return requirement-specific scenarios for the sample banking FSD.

    Each tuple contains:
        (scenario_type, scenario_description)
    """

    text = _normalize(
        f"{req.requirement_id} {req.title} {req.description}"
    )

    # FR-001: Validate sender and receiver accounts.
    if "account validation" in text:
        return [
            ("positive", "Verify transfer using existing sender and receiver accounts"),
            ("negative", "Verify rejection when the sender account does not exist"),
            ("negative", "Verify rejection when the receiver account does not exist"),
        ]

    # FR-002: Validate transfer amount.
    if "amount validation" in text:
        return [
            ("positive", "Verify transfer with a valid positive integer amount"),
            ("negative", "Verify rejection when transfer amount is zero"),
            ("negative", "Verify rejection when transfer amount is negative"),
            ("negative", "Verify rejection when transfer amount is decimal"),
            ("boundary", "Verify transfer with the minimum valid amount of one"),
        ]

    # FR-003: Check sufficient balance.
    if "sufficient balance" in text:
        return [
            ("positive", "Verify transfer when sender has sufficient balance"),
            ("negative", "Verify rejection when sender has insufficient balance"),
            ("boundary", "Verify transfer when amount equals available balance"),
        ]

    # FR-004: Prevent transfers to the same account.
    if "same account" in text:
        return [
            ("positive", "Verify transfer between two different accounts"),
            ("negative", "Verify rejection when sender and receiver are the same account"),
        ]

    # FR-005: Verify account balances are updated.
    if "balance update" in text:
        return [
            ("positive", "Verify sender debit and receiver credit after successful transfer"),
        ]

    # FR-006: Verify transaction records.
    if "transaction record" in text:
        return [
            ("positive", "Verify transaction history records a successful transfer"),
        ]

    # FR-007: Prevent duplicate transactions.
    if "duplicate" in text:
        return [
            ("positive", "Verify replay of the same request does not create a duplicate transfer"),
            ("negative", "Verify rejection when the same idempotency key is reused with different request data"),
        ]

    return []


def generate_scenarios(requirements: list[Requirement]) -> list[TestScenario]:
    scenarios = []

    for req in requirements:
        requirement_scenarios = _get_banking_scenarios(req)

        # Generic fallback for requirements outside the banking rules above.
        if not requirement_scenarios:
            scenario_types = identify_scenario_types(
                f"{req.title} {req.description}"
            )

            requirement_scenarios = [
                (
                    scenario_type,
                    SCENARIO_TEMPLATES[scenario_type].format(req.title.strip()),
                )
                for scenario_type in scenario_types
            ]

        for index, (scenario_type, scenario_description) in enumerate(
            requirement_scenarios,
            start=1,
        ):
            scenario_id = f"{req.requirement_id}-TS-{index:03d}"

            scenarios.append(
                TestScenario(
                    requirement_id=req.requirement_id,
                    scenario_id=scenario_id,
                    scenario_type=scenario_type,
                    scenario=scenario_description,
                )
            )

    return scenarios


def identify_uncovered_requirements(
    requirements: list[Requirement],
    scenarios: list[TestScenario],
) -> list[Requirement]:

    covered_ids = {
        scenario.requirement_id
        for scenario in scenarios
    }

    return [
        req
        for req in requirements
        if req.requirement_id not in covered_ids
    ]