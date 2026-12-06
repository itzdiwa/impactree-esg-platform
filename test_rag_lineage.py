
from rag.retriever import retrieve_evidence, COLLECTION_NAME


questions = [
    "What was the electricity consumption in FY2025?",
    "What were the Scope 1 and Scope 2 emissions in FY2025?",
    "What was the renewable energy share in FY2025?",
]


print("=" * 65)
print("RAG EVIDENCE LINEAGE TEST")
print("=" * 65)

for question in questions:

    print("\nQUESTION:", question)

    results = retrieve_evidence(
        question,
        top_k=5,
        collection_name=COLLECTION_NAME,
    )

    for item in results:

        metadata = item.get("metadata", {})

        print("\nSOURCE:", metadata.get("filename"))
        print("LOCATION:", metadata.get("source_location"))
        print("PAGE:", metadata.get("page_number"))
        print("TABLE:", metadata.get("table_number"))
        print("PARAGRAPH:", metadata.get("paragraph_number"))
        print("SHEET:", metadata.get("sheet_name"))
        print("ROW:", metadata.get("row_number"))
        print(
            "ROW RANGE:",
            metadata.get("row_start"),
            "-",
            metadata.get("row_end"),
        )

        print("TEXT:", item.get("text", "")[:300])

print("\n" + "=" * 65)
print("LINEAGE TEST COMPLETED")
print("=" * 65)
