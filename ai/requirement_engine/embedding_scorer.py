from dataclasses import dataclass

import numpy as np

from ai.rag.ingestion import generate_embedding
from ai.requirement_engine.schemas import Requirement, TestScenario
from ai.requirement_engine.ranking_schemas import EmbeddingScore

class EmbeddingScoringError(Exception):
    """Raised when scenario embedding scoring fails."""


def calculate_cosine_similarity(
    embedding_a: list[float],
    embedding_b: list[float],
) -> float:
    vector_a = np.asarray(embedding_a, dtype=float)
    vector_b = np.asarray(embedding_b, dtype=float)

    if vector_a.shape != vector_b.shape:
        raise ValueError("Embedding dimensions do not match.")

    norm_a = np.linalg.norm(vector_a)
    norm_b = np.linalg.norm(vector_b)

    if norm_a == 0 or norm_b == 0:
        raise ValueError("Cannot compare zero-length embeddings.")

    return float(
        np.dot(vector_a, vector_b) / (norm_a * norm_b)
    )


@dataclass
class EmbeddingContext:
    requirement_embedding: list[float]
    rule_embeddings: list[list[float]]


def prepare_embedding_context(
    requirement: Requirement,
    retrieved_rules: list[dict] | None = None,
) -> EmbeddingContext:
    """
    Generate reusable embeddings once per requirement.
    """

    try:
        requirement_text = (
            f"{requirement.title}. "
            f"{requirement.description}"
        )

        requirement_embedding = generate_embedding(
            requirement_text
        )

        rule_embeddings = []

        for rule in retrieved_rules or []:
            content = rule.get("content", "").strip()

            if content:
                rule_embeddings.append(
                    generate_embedding(content)
                )

        return EmbeddingContext(
            requirement_embedding=requirement_embedding,
            rule_embeddings=rule_embeddings,
        )

    except Exception as exc:
        raise EmbeddingScoringError(
            f"Failed to prepare embeddings for "
            f"{requirement.requirement_id}: {exc}"
        ) from exc


def score_scenario_embedding(
    scenario: TestScenario,
    context: EmbeddingContext,
) -> EmbeddingScore:
    """
    Score one scenario using precomputed embeddings.
    """

    try:
        scenario_embedding = generate_embedding(
            scenario.scenario
        )

        requirement_similarity = calculate_cosine_similarity(
            scenario_embedding,
            context.requirement_embedding,
        )

        rule_similarities = [
            calculate_cosine_similarity(
                scenario_embedding,
                rule_embedding,
            )
            for rule_embedding in context.rule_embeddings
        ]

        business_rule_similarity = (
            sum(rule_similarities) / len(rule_similarities)
            if rule_similarities
            else None
        )

        if business_rule_similarity is not None:
            embedding_score = (
                requirement_similarity * 0.70
                + business_rule_similarity * 0.30
            )
        else:
            embedding_score = requirement_similarity

        embedding_score = max(
            0.0,
            min(100.0, embedding_score * 100),
        )

        return EmbeddingScore(
            requirement_similarity=requirement_similarity,
            business_rule_similarity=business_rule_similarity,
            embedding_score=embedding_score,
        )

    except Exception as exc:
        raise EmbeddingScoringError(
            f"Failed to score scenario {scenario.scenario_id}: {exc}"
        ) from exc