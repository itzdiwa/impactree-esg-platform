
from rag.chunking import chunk_text


def main():
    sample_text = """
    ESG Sustainability Report FY2025

    Environmental Performance:
    Total Scope 1 emissions were 85 tCO2e.
    Total Scope 2 emissions were 42 tCO2e.

    Social Performance:
    The organization employed 250 people.
    Women employees accounted for 110 people.

    Governance Performance:
    The board maintained independent representation.
    """

    metadata = {
        "filename": "sample_esg_report.pdf",
        "file_type": "pdf",
    }

    chunks = chunk_text(
        sample_text,
        metadata=metadata,
        chunk_size=150,
        overlap=30,
    )

    print("=" * 50)
    print("DOCUMENT CHUNKING TEST")
    print("=" * 50)

    print(f"Total chunks: {len(chunks)}")

    for chunk in chunks:
        print("\n" + "-" * 40)
        print("Chunk ID:", chunk["chunk_id"])
        print("Metadata:", chunk["metadata"])
        print("Text:", chunk["text"])

    assert len(chunks) > 1
    assert all(chunk["text"].strip() for chunk in chunks)
    assert all(
        chunk["metadata"]["filename"] == "sample_esg_report.pdf"
        for chunk in chunks
    )

    print("\nPASS: Document chunking works correctly.")


if __name__ == "__main__":
    main()
