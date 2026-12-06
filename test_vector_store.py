
from rag.chunking import chunk_text
from rag.vector_store import (
    index_chunks,
    search_chunks,
    get_collection_stats,
)


def main():
    sample_text = """
    Environmental Performance:
    Scope 1 emissions were 85 tCO2e in FY2025.
    Scope 2 emissions were 42 tCO2e in FY2025.

    Electricity consumption was 125000 kWh in FY2025.

    Social Performance:
    The organization employed 250 people.
    Women employees accounted for 110 people.
    """

    metadata = {
        "filename": "vector_store_test_report.txt",
        "file_type": "txt",
    }

    chunks = chunk_text(
        sample_text,
        metadata=metadata,
        chunk_size=200,
        overlap=30,
    )

    print("=" * 55)
    print("CHROMADB VECTOR STORE TEST")
    print("=" * 55)

    print("\n1. Indexing document chunks")

    indexing_result = index_chunks(
        chunks,
        document_id="vector_store_test_document",
        collection_name="esg_vector_store_test",
    )

    print(indexing_result)

    assert indexing_result["status"] == "success"
    assert indexing_result["indexed_count"] == len(chunks)

    print("\n2. Checking collection statistics")

    stats = get_collection_stats(
        collection_name="esg_vector_store_test"
    )

    print(stats)

    assert stats["total_chunks"] == len(chunks)

    print("\n3. Testing repeated indexing")

    second_indexing = index_chunks(
        chunks,
        document_id="vector_store_test_document",
        collection_name="esg_vector_store_test",
    )

    updated_stats = get_collection_stats(
        collection_name="esg_vector_store_test"
    )

    print("Repeated indexing:", second_indexing)
    print("Chunks after repeated indexing:", updated_stats["total_chunks"])

    assert updated_stats["total_chunks"] == len(chunks)

    print("\n4. Searching for relevant ESG evidence")

    query = "What were the Scope 1 and Scope 2 emissions in FY2025?"

    results = search_chunks(
        query,
        top_k=3,
        collection_name="esg_vector_store_test",
    )

    for index, result in enumerate(results, start=1):
        print(f"\nResult {index}")
        print("Chunk ID:", result["chunk_id"])
        print("Source:", result["metadata"].get("filename"))
        print("Distance:", result["distance"])
        print("Text:", result["text"])

    assert len(results) > 0
    assert all(result["text"] for result in results)

    print("\nPASS: ChromaDB indexing and retrieval work correctly.")


if __name__ == "__main__":
    main()
