
from collections import defaultdict

from ai.requirement_engine.schemas import Requirement, TestScenario
from ai.requirement_engine.ranking_schemas import RankedScenario
from ai.requirement_engine.embedding_scorer import (
    prepare_embedding_context,
    score_scenario_embedding,
)
from ai.llm.scenario_evaluator import (
    evaluate_scenario,
    ScenarioEvaluationError,
)


class ScenarioRankingError(Exception):
    """Raised when scenario ranking fails."""


EMBEDDING_WEIGHT = 0.40
RELEVANCE_WEIGHT = 0.25
BUSINESS_RULE_WEIGHT = 0.20
TYPE_WEIGHT = 0.15

ACCEPTANCE_THRESHOLD = 85.0
REVIEW_THRESHOLD = 70.0


def calculate_hybrid_score(
    embedding_score: float,
    requirement_relevance: float,
    business_rule_alignment: float,
    scenario_type_correctness: float,
) -> tuple[float, float]:
    """
    Calculate the weighted LLM score and final hybrid score.
    """

    llm_score = (
        requirement_relevance * RELEVANCE_WEIGHT
        + business_rule_alignment * BUSINESS_RULE_WEIGHT
        + scenario_type_correctness * TYPE_WEIGHT
    ) / (
        RELEVANCE_WEIGHT
        + BUSINESS_RULE_WEIGHT
        + TYPE_WEIGHT
    )

    final_score = (
        embedding_score * EMBEDDING_WEIGHT
        + requirement_relevance * RELEVANCE_WEIGHT
        + business_rule_alignment * BUSINESS_RULE_WEIGHT
        + scenario_type_correctness * TYPE_WEIGHT
    )

    return round(llm_score, 2), round(final_score, 2)


def determine_scenario_status(
    final_score: float,
    is_rule_compliant: bool,
    has_logical_contradiction: bool,
) -> str:
    """
    Determine scenario status using score thresholds
    and validation results.
    """

    if not is_rule_compliant:
        return "rejected"

    if has_logical_contradiction:
        return "review"

    if final_score >= ACCEPTANCE_THRESHOLD:
        return "accepted"

    if final_score >= REVIEW_THRESHOLD:
        return "review"

    return "rejected"


def rank_scenarios(
    requirement: Requirement,
    scenarios: list[TestScenario],
    retrieved_rules: list[dict] | None = None,
) -> list[RankedScenario]:
    """
    Evaluate, score, and rank scenarios independently
    within their scenario types.
    """

    try:
        if not scenarios:
            return []

        # Prepare requirement and business-rule embeddings once.
        embedding_context = prepare_embedding_context(
            requirement=requirement,
            retrieved_rules=retrieved_rules,
        )

        ranked_scenarios = []

        for scenario in scenarios:

            # 1. Calculate embedding similarity.
            embedding_result = score_scenario_embedding(
                scenario=scenario,
                context=embedding_context,
            )

            # 2. Evaluate scenario using the LLM and
            # deterministic business-rule validator.
            evaluation = evaluate_scenario(
                requirement=requirement,
                scenario=scenario,
                retrieved_rules=retrieved_rules,
            )

            # 3. Calculate hybrid score.
            llm_score, final_score = calculate_hybrid_score(
                embedding_score=embedding_result.embedding_score,
                requirement_relevance=evaluation.requirement_relevance,
                business_rule_alignment=evaluation.business_rule_alignment,
                scenario_type_correctness=evaluation.scenario_type_correctness,
            )

            # 4. Determine final status.
            status = determine_scenario_status(
                final_score=final_score,
                is_rule_compliant=evaluation.is_rule_compliant,
                has_logical_contradiction=evaluation.has_logical_contradiction,
            )

            ranked_scenarios.append(
                {
                    "scenario_id": scenario.scenario_id,
                    "requirement_id": scenario.requirement_id,
                    "scenario_type": scenario.scenario_type,
                    "scenario": scenario.scenario,
                    "embedding_score": embedding_result.embedding_score,
                    "requirement_relevance": evaluation.requirement_relevance,
                    "business_rule_alignment": evaluation.business_rule_alignment,
                    "scenario_type_correctness": evaluation.scenario_type_correctness,
                    "llm_score": llm_score,
                    "final_score": final_score,
                    "has_logical_contradiction": evaluation.has_logical_contradiction,
                    "is_rule_compliant": evaluation.is_rule_compliant,
                    "rule_violations": evaluation.rule_violations,
                    "issues": evaluation.issues,
                    "status": status,
                    "explanation": evaluation.explanation,
                }
            )

        # 5. Group scenarios by type and rank independently.
        grouped = defaultdict(list)

        for item in ranked_scenarios:
            grouped[item["scenario_type"]].append(item)

        final_results = []

        for scenario_type in ("positive", "negative", "boundary"):
            group = grouped[scenario_type]

            # Valid scenarios rank above rejected scenarios.
            group.sort(
                key=lambda item: (
                    item["status"] != "rejected",
                    item["final_score"],
                ),
                reverse=True,
            )

            for position, item in enumerate(group, start=1):
                item["rank"] = position
                final_results.append(RankedScenario(**item))

        return final_results

    except ScenarioRankingError:
        raise

    except Exception as exc:
        raise ScenarioRankingError(
            f"Scenario ranking failed: {exc}"
        ) from exc
