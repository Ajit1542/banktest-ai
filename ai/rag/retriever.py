
import chromadb

from ai.rag.ingestion import (
    CHROMA_PATH,
    COLLECTION_NAME,
    generate_embedding,
    KnowledgeBaseIngestionError,
)


class RetrievalError(Exception):
    """Raised when business-rule retrieval fails."""


def retrieve_relevant_rules(
    query: str,
    top_k: int = 3,
) -> list[dict]:
    """
    Retrieve the most relevant business rules for a text query.

    Lower cosine distance indicates greater similarity.
    """

    if not isinstance(query, str) or not query.strip():
        raise ValueError("Query cannot be empty.")

    if not isinstance(top_k, int) or isinstance(top_k, bool) or top_k <= 0:
        raise ValueError("top_k must be a positive integer.")

    try:
        client = chromadb.PersistentClient(
            path=str(CHROMA_PATH)
        )

        collection = client.get_collection(
            name=COLLECTION_NAME
        )

        query_embedding = generate_embedding(query)

        result = collection.query(
            query_embeddings=[query_embedding],
            n_results=min(top_k, collection.count()),
            include=["documents", "metadatas", "distances"],
        )

        retrieved_rules = []

        for index, document in enumerate(result["documents"][0]):
            metadata = result["metadatas"][0][index]
            distance = result["distances"][0][index]

            retrieved_rules.append(
                {
                    "rule_id": metadata["rule_id"],
                    "title": metadata["title"],
                    "source": metadata["source"],
                    "content": document,
                    "distance": distance,
                }
            )

        return retrieved_rules

    except KnowledgeBaseIngestionError as exc:
        raise RetrievalError(
            f"Could not generate query embedding: {exc}"
        ) from exc
    except Exception as exc:
        raise RetrievalError(
            f"Business-rule retrieval failed: {exc}"
        ) from exc


def retrieve_rules_for_requirement(
    requirement,
    top_k: int = 3,
) -> list[dict]:
    """
    Retrieve business rules using a Requirement object.
    """

    query = (
        f"Requirement: {requirement.title}\n"
        f"Description: {requirement.description}"
    )

    return retrieve_relevant_rules(
        query=query,
        top_k=top_k,
    )
