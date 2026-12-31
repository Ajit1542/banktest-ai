
from ai.requirement_engine.schemas import Requirement


def build_scenario_prompt(
    requirement: Requirement,
    retrieved_rules: list[dict] | None = None,
) -> str:
    """
    Build a requirement-specific scenario-generation prompt
    enriched with relevant retrieved business rules.
    """

    # Format retrieved business rules for the LLM.
    if retrieved_rules:
        rule_context = "\n\n".join(
            (
                f"Rule ID: {rule['rule_id']}\n"
                f"Rule Title: {rule['title']}\n"
                f"Rule Details:\n{rule['content']}"
            )
            for rule in retrieved_rules
        )
    else:
        rule_context = (
            "No relevant business rules were retrieved. "
            "Use only the functional requirement below."
        )

    # Apply sufficient-balance guidance only when relevant.
    requirement_text = (
        f"{requirement.title} {requirement.description}"
    ).lower()

    is_sufficient_balance = any(
        phrase in requirement_text
        for phrase in (
            "sufficient balance",
            "insufficient balance",
            "available balance",
            "enough funds",
            "sufficient funds",
        )
    )

    balance_guidance = ""

    if is_sufficient_balance:
        balance_guidance = """
SPECIAL GUIDANCE FOR SUFFICIENT BALANCE VALIDATION:

- Positive: sender balance is greater than the transfer amount.
  The transfer must succeed.

- Negative: sender balance is less than the transfer amount.
  The transfer must be rejected due to insufficient funds.

- Boundary: sender balance equals the transfer amount.
  The transfer must succeed because the sender has exactly
  enough funds.

Do not describe a valid boundary condition as a failure.
"""

    return f"""
You are a senior banking software test analyst.

Your task is to generate test scenarios for the following
functional requirement.

FUNCTIONAL REQUIREMENT:

Requirement ID:
{requirement.requirement_id}

Requirement Title:
{requirement.title}

Requirement Description:
{requirement.description}


RETRIEVED BUSINESS RULES:

The following rules were retrieved from the banking knowledge
base using semantic search:

{rule_context}


INSTRUCTIONS:

1. Generate exactly three test scenarios.

2. Generate exactly one scenario of each type:
   - positive
   - negative
   - boundary

3. Every scenario must directly validate the given functional
   requirement.

4. The functional requirement is the primary source for
   deciding what must be tested.

5. Use retrieved business rules as supporting context only
   when they are relevant to the functional requirement.

6. Do not apply unrelated retrieved business rules.

7. Do not invent business rules, features, errors, or workflows.

8. Use realistic banking examples.

9. Keep each scenario clear, specific, and independently
   testable.

10. A positive scenario must describe valid input or a valid
    condition where the requirement is successfully satisfied.

11. A negative scenario must describe invalid input or an
    invalid condition where the requirement is rejected or
    prevented.

12. A boundary scenario must describe a meaningful edge value
    or edge condition relevant to the requirement.

13. Ensure each scenario description logically matches its
    scenario_type.

14. Do not assume that a boundary condition must fail.
    Its expected behavior must follow the applicable business
    rule.

{balance_guidance}

OUTPUT REQUIREMENTS:

Return only valid JSON.

Use this exact structure:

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
