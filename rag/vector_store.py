
import hashlib
from pathlib import Path

import chromadb

from rag.embeddings import generate_embedding, generate_embeddings


# Persistent database location.
PROJECT_ROOT = Path(__file__).resolve().parent.parent
CHROMA_DB_PATH = PROJECT_ROOT / "data" / "chroma_db"

COLLECTION_NAME = "esg_documents"


# Initialize persistent ChromaDB client.
client = chromadb.PersistentClient(
    path=str(CHROMA_DB_PATH)
)


def get_collection(collection_name: str = COLLECTION_NAME):
    """Get or create the ESG document collection."""

    return client.get_or_create_collection(
        name=collection_name,
        metadata={"hnsw:space": "cosine"},
    )


def index_chunks(
    chunks: list[dict],
    document_id: str | None = None,
    collection_name: str = COLLECTION_NAME,
) -> dict:
    """
    Generate embeddings and store document chunks in ChromaDB.

    Each chunk retains its document metadata.
    Re-indexing the same document updates its existing chunk IDs.
    """

    if not chunks:
        return {
            "status": "no_chunks",
            "indexed_count": 0,
            "document_id": document_id,
        }

    filename = chunks[0].get("metadata", {}).get(
        "filename", "unknown_document"
    )

    if document_id is None:
        document_id = hashlib.sha256(
            filename.encode("utf-8")
        ).hexdigest()[:16]

    texts = [chunk["text"] for chunk in chunks]

    if any(not isinstance(text, str) or not text.strip() for text in texts):
        raise ValueError("All chunks must contain non-empty text")

    embeddings = generate_embeddings(texts)

    if len(embeddings) != len(chunks):
        raise RuntimeError("Embedding count does not match chunk count")

    ids = []
    documents = []
    metadatas = []

    for index, chunk in enumerate(chunks):
        chunk_id = f"{document_id}_{chunk['chunk_id']}"

        metadata = dict(chunk.get("metadata", {}))
        metadata["document_id"] = document_id

        # ChromaDB metadata values must be scalar values.
        safe_metadata = {}

        for key, value in metadata.items():
            if value is None:
                continue

            if isinstance(value, (str, int, float, bool)):
                safe_metadata[key] = value
            else:
                safe_metadata[key] = str(value)

        ids.append(chunk_id)
        documents.append(chunk["text"])
        metadatas.append(safe_metadata)

    collection = get_collection(collection_name)

    # Upsert prevents duplicate IDs when the same document is indexed again.
    collection.upsert(
        ids=ids,
        documents=documents,
        embeddings=embeddings,
        metadatas=metadatas,
    )

    return {
        "status": "success",
        "document_id": document_id,
        "filename": filename,
        "indexed_count": len(ids),
        "collection_name": collection_name,
    }


def search_chunks(
    query: str,
    top_k: int = 5,
    collection_name: str = COLLECTION_NAME,
) -> list[dict]:
    """Retrieve relevant evidence chunks and remove exact duplicates."""

    if not isinstance(query, str) or not query.strip():
        raise ValueError("Search query cannot be empty")

    if top_k <= 0:
        raise ValueError("top_k must be greater than zero")

    collection = get_collection(collection_name)

    total_chunks = collection.count()

    if total_chunks == 0:
        return []

    query_embedding = generate_embedding(query)

    # Retrieve additional candidates to compensate for duplicates.
    candidate_count = min(
        total_chunks,
        max(top_k * 10, top_k)
    )

    results = collection.query(
        query_embeddings=[query_embedding],
        n_results=candidate_count,
        include=["documents", "metadatas", "distances"],
    )

    retrieved_chunks = []
    seen_chunks = set()

    for index, chunk_id in enumerate(results["ids"][0]):

        chunk_text = results["documents"][0][index]
        metadata = results["metadatas"][0][index] or {}

        # Identify equivalent content at the same source location.
        source_location = (
            metadata.get("source_location")
            or metadata.get("page_number")
            or metadata.get("row_number")
            or metadata.get("paragraph_number")
            or ""
        )

        duplicate_key = (
            chunk_text.strip(),
            str(source_location),
            str(metadata.get("file_type", "")).upper(),
        )

        if duplicate_key in seen_chunks:
            continue

        seen_chunks.add(duplicate_key)

        retrieved_chunks.append({
            "chunk_id": chunk_id,
            "text": chunk_text,
            "metadata": metadata,
            "distance": results["distances"][0][index],
        })

        if len(retrieved_chunks) >= top_k:
            break

    return retrieved_chunks


def get_collection_stats(
    collection_name: str = COLLECTION_NAME,
) -> dict:
    """Return collection information."""

    collection = get_collection(collection_name)

    return {
        "collection_name": collection_name,
        "total_chunks": collection.count(),
        "database_path": str(CHROMA_DB_PATH),
    }
