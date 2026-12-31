
from ai.requirement_engine.schemas import Requirement


def build_scenario_prompt(requirement: Requirement) -> str:
    """
    Build a prompt to generate banking test scenarios
    for a specific functional requirement.
    """

    return f"""
You are a senior banking software test analyst.

Your task is to generate test scenarios for the following
functional requirement.

REQUIREMENT ID:
{requirement.requirement_id}

REQUIREMENT TITLE:
{requirement.title}

REQUIREMENT DESCRIPTION:
{requirement.description}

INSTRUCTIONS:

1. Generate exactly three test scenarios.
2. Generate one positive scenario.
3. Generate one negative scenario.
4. Generate one boundary scenario.
5. Every scenario must directly validate the given requirement.
6. Do not introduce features, business rules, or workflows
   that are not mentioned in the requirement.
7. Use realistic banking examples.
8. Keep each scenario clear, specific, and independently testable.
9. Use the exact requirement ID provided above.
10. A positive scenario must describe a valid input where the
    requirement is successfully satisfied.

11. A negative scenario must describe an invalid input or
    condition where the requirement must reject or prevent
    the operation.

12. A boundary scenario must test an edge value, such as an
    exact balance equal to the transfer amount.

13. For sufficient balance validation:
    - Positive: available balance is greater than transfer amount.
    - Negative: available balance is less than transfer amount.
    - Boundary: available balance equals transfer amount.

14. Ensure the scenario description logically matches its
    scenario_type.
RETURN ONLY VALID JSON.
15. For sufficient balance validation, use these exact business rules:

    - Positive: sender balance > transfer amount.
      The transfer must succeed.

    - Negative: sender balance < transfer amount.
      The transfer must be rejected due to insufficient funds.

    - Boundary: sender balance == transfer amount.
      The transfer must succeed because the sender has exactly
      enough funds.

16. Never invent errors such as overflow, unless explicitly
    mentioned in the requirement.

17. Do not describe a valid boundary condition as a failure.

Follow this exact structure:

{{
    "scenarios": [
        {{
            "requirement_id": "{requirement.requirement_id}",
            "scenario_id": "SC-{requirement.requirement_id}-001",
            "scenario_type": "positive",
            "scenario": "Description of the positive scenario"
        }},
        {{
            "requirement_id": "{requirement.requirement_id}",
            "scenario_id": "SC-{requirement.requirement_id}-002",
            "scenario_type": "negative",
            "scenario": "Description of the negative scenario"
        }},
        {{
            "requirement_id": "{requirement.requirement_id}",
            "scenario_id": "SC-{requirement.requirement_id}-003",
            "scenario_type": "boundary",
            "scenario": "Description of the boundary scenario"
        }}
    ]
}}

Do not include explanations, Markdown code fences, or text
outside the JSON object.
"""
