
import pytest

from ai.requirement_engine.schemas import Requirement, TestScenario
from ai.requirement_engine.ranking_schemas import (
    EmbeddingScore,
    ScenarioEvaluation,
)
from ai.requirement_engine.embedding_scorer import EmbeddingContext
from ai.requirement_engine.scenario_ranker import (
    calculate_hybrid_score,
    determine_scenario_status,
    rank_scenarios,
)


@pytest.fixture
def requirement():
    return Requirement(
        requirement_id="FR-003",
        title="Sufficient Balance",
        description=(
            "The sender must have sufficient balance "
            "to complete a fund transfer."
        ),
    )


@pytest.fixture
def scenarios():
    return [
        TestScenario(
            scenario_id="SC-001",
            requirement_id="FR-003",
            scenario_type="positive",
            scenario="Transfer succeeds when the sender has sufficient funds.",
        ),
        TestScenario(
            scenario_id="SC-002",
            requirement_id="FR-003",
            scenario_type="positive",
            scenario="Transfer succeeds when the sender has exactly the required funds.",
        ),
        TestScenario(
            scenario_id="SC-003",
            requirement_id="FR-003",
            scenario_type="negative",
            scenario="Transfer is rejected when the sender has insufficient funds.",
        ),
    ]


# --------------------------------------------------
# Hybrid scoring tests
# --------------------------------------------------

def test_calculate_hybrid_score():
    llm_score, final_score = calculate_hybrid_score(
        embedding_score=80,
        requirement_relevance=90,
        business_rule_alignment=85,
        scenario_type_correctness=95,
    )

    assert llm_score == 89.58
    assert final_score == 85.75


# --------------------------------------------------
# Scenario status tests
# --------------------------------------------------

@pytest.mark.parametrize(
    "score, expected_status",
    [
        (90, "accepted"),
        (85, "accepted"),
        (75, "review"),
        (70, "review"),
        (60, "rejected"),
    ],
)
def test_determine_scenario_status(score, expected_status):
    status = determine_scenario_status(
        final_score=score,
        is_rule_compliant=True,
        has_logical_contradiction=False,
    )

    assert status == expected_status


def test_non_compliant_scenario_is_rejected_even_with_high_score():
    status = determine_scenario_status(
        final_score=98,
        is_rule_compliant=False,
        has_logical_contradiction=False,
    )

    assert status == "rejected"


def test_logical_contradiction_requires_review():
    status = determine_scenario_status(
        final_score=95,
        is_rule_compliant=True,
        has_logical_contradiction=True,
    )

    assert status == "review"


# --------------------------------------------------
# Ranking tests
# --------------------------------------------------

def test_rank_scenarios_returns_empty_list_for_no_scenarios(
    requirement,
):
    result = rank_scenarios(
        requirement=requirement,
        scenarios=[],
    )

    assert result == []


def test_scenarios_are_ranked_separately_by_type(
    requirement,
    scenarios,
    monkeypatch,
):
    # Mock embedding context preparation.
    monkeypatch.setattr(
        "ai.requirement_engine.scenario_ranker.prepare_embedding_context",
        lambda requirement, retrieved_rules=None: EmbeddingContext(
            requirement_embedding=[1.0],
            rule_embeddings=[],
        ),
    )

    # Give each scenario a different embedding score.
    embedding_scores = {
        "SC-001": 80,
        "SC-002": 95,
        "SC-003": 85,
    }

    def mock_embedding_score(scenario, context):
        score = embedding_scores[scenario.scenario_id]

        return EmbeddingScore(
            requirement_similarity=score / 100,
            business_rule_similarity=None,
            embedding_score=score,
        )

    monkeypatch.setattr(
        "ai.requirement_engine.scenario_ranker.score_scenario_embedding",
        mock_embedding_score,
    )

    # Return a valid, compliant evaluation for every scenario.
    def mock_evaluate_scenario(
        requirement,
        scenario,
        retrieved_rules=None,
    ):
        return ScenarioEvaluation(
            requirement_relevance=90,
            business_rule_alignment=90,
            scenario_type_correctness=90,
            has_logical_contradiction=False,
            issues=[],
            explanation="Scenario is relevant and logically valid.",
            rule_violations=[],
            is_rule_compliant=True,
        )

    monkeypatch.setattr(
        "ai.requirement_engine.scenario_ranker.evaluate_scenario",
        mock_evaluate_scenario,
    )

    result = rank_scenarios(
        requirement=requirement,
        scenarios=scenarios,
    )

    positive_results = [
        item for item in result
        if item.scenario_type == "positive"
    ]

    negative_results = [
        item for item in result
        if item.scenario_type == "negative"
    ]

    # Higher-scoring positive scenario should rank first.
    assert positive_results[0].scenario_id == "SC-002"
    assert positive_results[0].rank == 1

    assert positive_results[1].scenario_id == "SC-001"
    assert positive_results[1].rank == 2

    # Negative scenarios have their own ranking sequence.
    assert negative_results[0].scenario_id == "SC-003"
    assert negative_results[0].rank == 1


def test_rule_non_compliant_scenario_is_rejected(
    requirement,
    scenarios,
    monkeypatch,
):
    monkeypatch.setattr(
        "ai.requirement_engine.scenario_ranker.prepare_embedding_context",
        lambda requirement, retrieved_rules=None: EmbeddingContext(
            requirement_embedding=[1.0],
            rule_embeddings=[],
        ),
    )

    monkeypatch.setattr(
        "ai.requirement_engine.scenario_ranker.score_scenario_embedding",
        lambda scenario, context: EmbeddingScore(
            requirement_similarity=0.95,
            business_rule_similarity=None,
            embedding_score=95,
        ),
    )

    monkeypatch.setattr(
        "ai.requirement_engine.scenario_ranker.evaluate_scenario",
        lambda requirement, scenario, retrieved_rules=None: ScenarioEvaluation(
            requirement_relevance=95,
            business_rule_alignment=95,
            scenario_type_correctness=95,
            has_logical_contradiction=False,
            issues=[],
            explanation="High relevance but violates a business rule.",
            rule_violations=[
                "Insufficient funds cannot result in a successful transfer."
            ],
            is_rule_compliant=False,
        ),
    )

    result = rank_scenarios(
        requirement=requirement,
        scenarios=[scenarios[0]],
    )

    assert len(result) == 1
    assert result[0].status == "rejected"
    assert result[0].is_rule_compliant is False
    assert len(result[0].rule_violations) == 1
