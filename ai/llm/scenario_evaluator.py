
import json
import re

from ai.llm.ollama_client import generate_response
from ai.requirement_engine.schemas import Requirement, TestScenario
from ai.requirement_engine.ranking_schemas import ScenarioEvaluation
from ai.requirement_engine.scenario_rule_validator import (
    validate_scenario_rules,
)

class ScenarioEvaluationError(Exception):
    """Raised when scenario evaluation fails."""


def build_evaluation_prompt(
    requirement: Requirement,
    scenario: TestScenario,
    retrieved_rules: list[dict] | None = None,
) -> str:
    """
    Build a prompt to evaluate one test scenario
    against its functional requirement and business rules.
    """

    rules_text = "No supporting business rules were retrieved."

    if retrieved_rules:
        rules_text = "\n".join(
            f"""
Rule ID: {rule.get('rule_id', 'N/A')}
Title: {rule.get('title', 'N/A')}
Content: {rule.get('content', '')}
"""
            for rule in retrieved_rules
        )

    return f"""
You are a senior banking software test analyst.

Evaluate the following test scenario independently.

FUNCTIONAL REQUIREMENT:
ID: {requirement.requirement_id}
Title: {requirement.title}
Description: {requirement.description}

TEST SCENARIO:
Scenario ID: {scenario.scenario_id}
Scenario Type: {scenario.scenario_type}
Scenario Description: {scenario.scenario}

SUPPORTING BUSINESS RULES:
{rules_text}

EVALUATION CRITERIA:

1. requirement_relevance:
   Does this scenario directly test the stated functional requirement?
   Score from 0 to 100.

2. business_rule_alignment:
   Does this scenario align with the supporting business rules?
   Score from 0 to 100.
   Do not invent rules that are not provided.

3. scenario_type_correctness:
   Does the scenario correctly represent its declared type
   (positive, negative, or boundary)?
   Score from 0 to 100.

4. has_logical_contradiction:
   Is there a logical contradiction with the requirement
   or the supporting business rules?

5. issues:
   List specific problems, if any.
   Return an empty list if there are no identified issues.

6. explanation:
   Briefly explain your evaluation.
   
CONTRADICTION DETECTION — CRITICAL:

Before assigning scores, explicitly examine the scenario's
condition, action, and expected outcome.

For example, under a sufficient-balance requirement:

- Sufficient balance + successful transfer = valid positive scenario.
- Insufficient balance + rejected transfer = valid negative scenario.
- Insufficient balance + successful transfer = logical contradiction.
- Exact balance + successful transfer = valid boundary scenario,
  if exact balance is supported by the requirement or business rules.

Do not consider a scenario correct merely because it mentions
the requirement's keywords.

If the scenario's expected outcome violates a supplied business rule:
- Set has_logical_contradiction to true.
- Add the contradiction to issues.
- Reduce business_rule_alignment substantially.
- Reduce scenario_type_correctness if appropriate.

A contradiction must not receive a high overall evaluation.

IMPORTANT:
- The functional requirement is the primary source of truth.
- Supporting business rules provide additional context.
- Judge the actual meaning, not just keyword overlap.
- Do not reward a scenario merely because it repeats requirement keywords.
- Do not introduce unrelated banking functionality.
- Do not invent unstated business rules.
- Evaluate only the supplied scenario.
- Use conservative and evidence-based scores.
- Return valid JSON only. Do not include Markdown or commentary.

EXPECTED JSON STRUCTURE:
{{
    "requirement_relevance": 90,
    "business_rule_alignment": 85,
    "scenario_type_correctness": 95,
    "has_logical_contradiction": false,
    "issues": [],
    "explanation": "The scenario directly tests the stated requirement."
}}
"""


def parse_evaluation_response(response: str) -> ScenarioEvaluation:
    """
    Parse and validate the LLM evaluation response.
    """

    try:
        cleaned = response.strip()

        # Remove optional Markdown JSON fences.
        cleaned = re.sub(
            r"^```(?:json)?\s*",
            "",
            cleaned,
            flags=re.IGNORECASE,
        )
        cleaned = re.sub(r"\s*```$", "", cleaned)

        data = json.loads(cleaned)

        return ScenarioEvaluation.model_validate(data)

    except (json.JSONDecodeError, ValueError, TypeError) as exc:
        raise ScenarioEvaluationError(
            f"Invalid scenario evaluation response: {exc}"
        ) from exc


def evaluate_scenario(
    requirement: Requirement,
    scenario: TestScenario,
    retrieved_rules: list[dict] | None = None,
) -> ScenarioEvaluation:
    """
    Evaluate one scenario using the LLM.
    """

    try:
        prompt = build_evaluation_prompt(
            requirement=requirement,
            scenario=scenario,
            retrieved_rules=retrieved_rules,
        )

        response = generate_response(
            prompt,
            system_prompt=(
                "You are a precise banking software test quality evaluator. "
                "Return only valid JSON matching the requested structure."
            ),
        )

        evaluation = parse_evaluation_response(response)

        rule_violations = validate_scenario_rules(
            requirement=requirement,
            scenario=scenario,
            retrieved_rules=retrieved_rules,
        )

        evaluation.rule_violations = rule_violations
        evaluation.is_rule_compliant = not bool(rule_violations)

        return evaluation

    except ScenarioEvaluationError:
        raise

    except Exception as exc:
        raise ScenarioEvaluationError(
            f"Failed to evaluate scenario {scenario.scenario_id}: {exc}"
        ) from exc
