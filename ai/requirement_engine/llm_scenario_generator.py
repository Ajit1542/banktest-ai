
from ai.requirement_engine.schemas import Requirement, TestScenario
from ai.llm.ollama_client import generate_response
from ai.llm.prompt_builder import build_scenario_prompt
from ai.llm.response_parser import parse_scenarios
from ai.llm.semantic_validator import validate_scenario_semantics

def generate_scenarios_with_llm(
    requirement: Requirement
) -> list[TestScenario]:
    """
    Generate and validate test scenarios for one requirement
    using the local Ollama LLM.
    """

    # 1. Build a requirement-specific prompt.
    prompt = build_scenario_prompt(requirement)

    # 2. Get the model response.
    response = generate_response(prompt)

    # 3. Parse and validate the generated scenarios.
    scenarios = parse_scenarios(
        response,
        expected_requirement_id=requirement.requirement_id
    )

    scenarios = validate_scenario_semantics(
        requirement,
        scenarios
    )

    return scenarios
