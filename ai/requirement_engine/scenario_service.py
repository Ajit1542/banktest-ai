
import logging

from ai.requirement_engine.schemas import Requirement, TestScenario
from ai.requirement_engine.scenario_generator import generate_scenarios
from ai.requirement_engine.llm_scenario_generator import (
    generate_scenarios_with_llm
)
from ai.llm.ollama_client import (
    OllamaConnectionError,
    OllamaResponseError
)
from ai.llm.response_parser import LLMResponseValidationError
from ai.llm.semantic_validator import ScenarioSemanticError
from ai.rag.retriever import RetrievalError

logger = logging.getLogger(__name__)


LLM_ERRORS = (
    OllamaConnectionError,
    OllamaResponseError,
    LLMResponseValidationError,
    ScenarioSemanticError,
    RetrievalError,
)


def generate_scenarios_for_requirement(
    requirement: Requirement
) -> list[TestScenario]:
    """
    Generate scenarios using the LLM.
    Fall back to deterministic generation if LLM validation
    or communication fails.
    """

    try:
        scenarios = generate_scenarios_with_llm(requirement)

        logger.info(
            "LLM generated scenarios for %s",
            requirement.requirement_id
        )

        return scenarios

    except LLM_ERRORS as exc:
        logger.warning(
            "LLM generation failed for %s: %s. "
            "Using deterministic fallback.",
            requirement.requirement_id,
            exc
        )

        return generate_scenarios([requirement])
