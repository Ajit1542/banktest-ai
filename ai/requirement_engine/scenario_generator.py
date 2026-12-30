import re
from ai.requirement_engine.schemas import (
    TestScenario,
    Requirement
)


POSITIVE_KEYWORDS = [
    "valid",
    "sufficient",
    "successful",
    "exist",
    "greater than zero"
]

NEGATIVE_KEYWORDS = [
    "invalid",
    "insufficient",
    "must be rejected",
    "does not exist",
    "negative",
    "same account"
]

BOUNDARY_KEYWORDS = [
    "greater than zero",
    "equal to",
    "maximum",
    "minimum",
    "limit"
]

SCENARIO_TEMPLATES = {
    "positive": "Verify successful {}",
    "negative": "Verify rejection for {}",
    "boundary": "Verify boundary conditions for {}"
}

def _has_keyword(text: str, keyword: str) -> bool:
    """Return True if a single keyword/phrase matches on word boundaries."""
    return re.search(rf"\b{re.escape(keyword)}\b", text) is not None

def _contains_any_keyword(text: str, keywords: list[str]) -> bool:
    """Return True if any keyword matches as a whole word/phrase in text."""
    return any(
        re.search(rf"\b{re.escape(keyword)}\b", text) is not None
        for keyword in keywords
    )
def identify_scenario_types(description: str) -> list[str]:
    # 1. Convert the description to lowercase.
    normalized = re.sub(r"[^a-z0-9\s]+", " ", (description or "").lower())
    normalized = re.sub(r"\s+", " ", normalized).strip()
    if not normalized:
        return []
    # 2. Create an empty list to store scenario types.
    scenario_types:list[str] = []
    has_does_not_exist = _has_keyword(normalized, "does not exist")
    # 3. Check positive keywords.
    for keyword in POSITIVE_KEYWORDS:
        if keyword == "exist" and has_does_not_exist:
            continue
        if _has_keyword(normalized, keyword):
            scenario_types.append("positive")
            break
    # 4. Check negative keywords.
    if _contains_any_keyword(normalized, NEGATIVE_KEYWORDS):
        scenario_types.append("negative")
    # 5. Check boundary keywords.
    if _contains_any_keyword(normalized, BOUNDARY_KEYWORDS):
        scenario_types.append("boundary")
    # 6. Return the list.
    return scenario_types
    



def generate_scenarios(requirements: list[Requirement]) -> list[TestScenario]:
    scenarios = []
    for req in requirements:
        req_id = req.requirement_id
        title = req.title.strip()
        description = req.description.strip()
        scenario_types = identify_scenario_types(description)
        for index,scenario_type in enumerate(scenario_types,start=1):
            scenario_description = SCENARIO_TEMPLATES[scenario_type].format(title)
            scenario_id = f"{req_id}-TS-{index:03d}"
            scenarios.append(
                TestScenario(
                    requirement_id=req_id,
                    scenario_id=scenario_id,
                    scenario_type= scenario_type,
                    scenario=scenario_description
                )
            )
        
    return scenarios

def identify_uncovered_requirements(
    requirements: list[Requirement],
    scenarios: list[TestScenario]
) -> list[Requirement]:

    covered_ids = {
        scenario.requirement_id
        for scenario in scenarios
    }

    uncovered_ids = {
        req.requirement_id for req in requirements
    } - covered_ids

    return [
        req for req in requirements
        if req.requirement_id in uncovered_ids
    ]