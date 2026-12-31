
import re
from pathlib import Path

import chromadb
import httpx

from ai.llm.ollama_client import OLLAMA_BASE_URL


# Project paths
RAG_DIR = Path(__file__).resolve().parent
KNOWLEDGE_BASE_PATH = RAG_DIR / "knowledge_base"
CHROMA_PATH = RAG_DIR / "chroma_db"

# ChromaDB configuration
COLLECTION_NAME = "banktest_knowledge"
EMBEDDING_MODEL = "nomic-embed-text"

# Ollama configuration
EMBEDDING_TIMEOUT = 60.0


class KnowledgeBaseIngestionError(Exception):
    """Raised when knowledge-base ingestion fails."""


def generate_embedding(text: str) -> list[float]:
    """
    Generate an embedding for the supplied text using Ollama.
    """

    url = f"{OLLAMA_BASE_URL.rstrip('/')}/api/embeddings"

    try:
        response = httpx.post(
            url,
            json={
                "model": EMBEDDING_MODEL,
                "prompt": text,
            },
            timeout=EMBEDDING_TIMEOUT,
        )
        response.raise_for_status()

        data = response.json()
        embedding = data.get("embedding")

        if not isinstance(embedding, list) or not embedding:
            raise KnowledgeBaseIngestionError(
                "Ollama returned an invalid or empty embedding."
            )

        return embedding

    except httpx.HTTPError as exc:
        raise KnowledgeBaseIngestionError(
            f"Could not generate embedding: {exc}"
        ) from exc
    except ValueError as exc:
        raise KnowledgeBaseIngestionError(
            "Ollama returned an invalid JSON response."
        ) from exc


def split_into_rule_chunks(
    document_text: str,
    source: str,
) -> list[dict]:
    """
    Split a Markdown document into complete business-rule chunks.

    Each rule must start with a heading such as:
    ## BR-003: Sufficient Balance Validation
    """

    heading_pattern = re.compile(
        r"^##\s+(BR-\d+)\s*:\s*(.+?)\s*$",
        re.MULTILINE,
    )

    headings = list(heading_pattern.finditer(document_text))
    chunks = []

    for index, heading in enumerate(headings):
        start = heading.start()

        if index + 1 < len(headings):
            end = headings[index + 1].start()
        else:
            end = len(document_text)

        rule_text = document_text[start:end].strip()

        rule_id = heading.group(1)
        title = heading.group(2).strip()

        if not rule_text:
            continue

        chunks.append(
            {
                "id": f"{source}:{rule_id}",
                "text": rule_text,
                "metadata": {
                    "rule_id": rule_id,
                    "title": title,
                    "source": source,
                    "module": Path(source).stem,
                },
            }
        )

    return chunks


def load_rule_chunks() -> list[dict]:
    """
    Read all Markdown files and extract business-rule chunks.
    """

    if not KNOWLEDGE_BASE_PATH.exists():
        raise KnowledgeBaseIngestionError(
            f"Knowledge-base directory not found: {KNOWLEDGE_BASE_PATH}"
        )

    markdown_files = sorted(KNOWLEDGE_BASE_PATH.glob("*.md"))

    if not markdown_files:
        raise KnowledgeBaseIngestionError(
            "No Markdown files found in the knowledge-base directory."
        )

    all_chunks = []

    for file_path in markdown_files:
        document_text = file_path.read_text(encoding="utf-8")

        chunks = split_into_rule_chunks(
            document_text=document_text,
            source=file_path.name,
        )

        print(f"{file_path.name}: {len(chunks)} rules extracted")

        all_chunks.extend(chunks)

    if not all_chunks:
        raise KnowledgeBaseIngestionError(
            "No business rules were extracted from the Markdown files."
        )

    ids = [chunk["id"] for chunk in all_chunks]

    if len(ids) != len(set(ids)):
        raise KnowledgeBaseIngestionError(
            "Duplicate business-rule IDs found across knowledge-base files."
        )

    return all_chunks


def ingest_knowledge_base() -> None:
    """
    Generate embeddings and upsert business rules into ChromaDB.
    """

    chunks = load_rule_chunks()

    print(f"\nTotal rules extracted: {len(chunks)}")
    print("Generating embeddings...")

    embeddings = []

    for chunk in chunks:
        embedding = generate_embedding(chunk["text"])
        embeddings.append(embedding)

        print(f"  Embedded: {chunk['metadata']['rule_id']}")

    client = chromadb.PersistentClient(
        path=str(CHROMA_PATH)
    )

    collection = client.get_or_create_collection(
        name=COLLECTION_NAME,
        metadata={"hnsw:space": "cosine"},
    )

    collection.upsert(
        ids=[chunk["id"] for chunk in chunks],
        documents=[chunk["text"] for chunk in chunks],
        metadatas=[chunk["metadata"] for chunk in chunks],
        embeddings=embeddings,
    )

    print("\nKnowledge-base ingestion completed.")
    print(f"Collection: {COLLECTION_NAME}")
    print(f"Rules processed: {len(chunks)}")
    print(f"Total rules stored: {collection.count()}")
    print(f"Database location: {CHROMA_PATH}")


if __name__ == "__main__":
    ingest_knowledge_base()
