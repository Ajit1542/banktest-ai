
from ai.requirement_engine.schemas import Requirement, TestScenario
from ai.llm.ollama_client import generate_response
from ai.llm.prompt_builder import build_scenario_prompt
from ai.llm.response_parser import parse_scenarios
from ai.llm.semantic_validator import validate_scenario_semantics
from ai.rag.retriever import retrieve_rules_for_requirement


def generate_scenarios_with_llm(
    requirement: Requirement
) -> list[TestScenario]:
    """
    Generate and validate test scenarios using:
    1. Semantic retrieval of relevant business rules.
    2. RAG-enriched prompt construction.
    3. Local Ollama LLM generation.
    4. JSON parsing and semantic validation.
    """

    # 1. Retrieve relevant business rules.
    retrieved_rules = retrieve_rules_for_requirement(
        requirement,
        top_k=3,
    )

    # 2. Build a prompt using the requirement and retrieved rules.
    prompt = build_scenario_prompt(
        requirement,
        retrieved_rules=retrieved_rules,
    )

    # 3. Generate scenarios using Ollama.
    response = generate_response(prompt)

    #temproary checking need to removed.
    # response = generate_response(prompt)

    if requirement.requirement_id == "FR-003":
        print("\n--- FR-003 RAW LLM RESPONSE ---")
        print(response)
        print("--- END RAW RESPONSE ---\n")

    # 4. Parse and validate the generated scenarios.
    scenarios = parse_scenarios(
        response,
        expected_requirement_id=requirement.requirement_id,
    )

    # 5. Validate known banking business rules.
    scenarios = validate_scenario_semantics(
        requirement,
        scenarios,
    )

    return scenarios
