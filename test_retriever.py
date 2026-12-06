
from rag.retriever import index_document, retrieve_evidence


SAMPLE_FILES = [
    "data/uploads/sample_esg_report.pdf",
    "data/uploads/sample_esg_report.docx",
    "data/uploads/sample_esg_data.xlsx",
]


def main():

    print("=" * 60)
    print("ESG DOCUMENT RETRIEVER TEST")
    print("=" * 60)

    # Index all three actual sample documents.
    print("\n1. Indexing sample ESG documents")

    for file_path in SAMPLE_FILES:
        result = index_document(file_path)

        print(f"\nFile: {file_path}")
        print("Result:", result)

        assert result["status"] == "success", (
            f"Indexing failed for {file_path}: {result}"
        )

    # Ask questions against the indexed documents.
    questions = [
        "What were the Scope 1 and Scope 2 emissions in FY2025?",
        "What was the electricity consumption in FY2025?",
        "How many women employees were there in FY2025?",
    ]

    print("\n2. Retrieving evidence for ESG questions")

    for question in questions:
        print("\n" + "-" * 60)
        print("Question:", question)

        results = retrieve_evidence(
            question,
            top_k=3,
        )

        assert results, f"No evidence retrieved for: {question}"

        for index, result in enumerate(results, start=1):
            print(f"\nResult {index}")
            print("Source:", result["metadata"].get("filename"))
            print("Distance:", round(result["distance"], 4))
            print("Evidence:", result["text"])

    print("\nPASS: ESG document indexing and retrieval completed.")


if __name__ == "__main__":
    main()
