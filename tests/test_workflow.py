
import sys
from pathlib import Path

# Add project root to Python import path.
PROJECT_ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(PROJECT_ROOT))

from agents.esg_workflow import run_esg_workflow

UPLOAD_DIR = PROJECT_ROOT / "data" / "uploads"


def main():
    print("=" * 65)
    print("IMPACTREE ESG LANGGRAPH WORKFLOW TEST")
    print("=" * 65)

    # Find sample ESG documents.
    document_paths = [
        str(path)
        for path in UPLOAD_DIR.iterdir()
        if path.suffix.lower() in {
            ".pdf", ".docx", ".xlsx", ".xlsm"
        }
    ]

    if not document_paths:
        print("No supported documents found in data/uploads.")
        return

    print("\nINPUT DOCUMENTS:")

    for path in document_paths:
        print("-", Path(path).name)

    result = run_esg_workflow(
        document_paths=document_paths,
        question="What was the electricity consumption in FY2025?"
    )



    print("\nWORKFLOW STATUS:")
    print(result.get("status"))

    print("\nDOCUMENT EXTRACTION:")
    for document in result.get("extracted_documents", []):
        print(
            f"- {document['filename']}: "
            f"{document['status']}"
        )

    print("\nESG CLASSIFICATION:")
    for filename, classification in result.get(
        "esg_classification", {}
    ).items():
        print(f"\n{filename}")
        print("Segments:", classification.get("total_segments"))
        print("Categories:", classification.get("category_counts"))

    print("\nEVIDENCE EXTRACTION:")
    print(
        "Total evidence records:",
        len(result.get("evidence_records", []))
    )

    for item in result.get("extraction_results", []):
        print(
            f"- {item['filename']}: "
            f"{item['total_evidence_records']} records"
        )

    print("\nCONFLICT DETECTION:")
    conflicts = result.get("conflict_results", {})
    print("Summary:", conflicts.get("summary", {}))

    print("\nEXECUTION PLAN:")

    for task in result.get("plan", []):
        print(
            f"{task['task_id']}. "
            f"{task['agent']} - {task['action']} "
            f"[{task['status']}]"
        )

    print("\nWORKFLOW TRACE:")

    for event in result.get("workflow_trace", []):
        print(
            f"[{event['agent']}] "
            f"{event['event']}: "
            f"{event['message']}"
        )

    print("\nERRORS:")
    for error in result.get("errors", []):
        print("-", error)

    print("\n" + "=" * 65)
    print("WORKFLOW TEST COMPLETED")
    print("=" * 65)

    print("\nCALCULATION RESULTS:")

    calculations = result.get("calculation_results", {})

    print("Summary:", calculations.get("summary", {}))

    for item in calculations.get("calculations", []):
        print(
            f"- {item.get('metric')}: "
            f"{item.get('value')} {item.get('unit', '')} "
            f"[{item.get('status')}]"
        )


    print("\nRAG INDEXING:")

    for item in result.get("rag_index_results", []):
        print(
            f"- {item.get('filename')}: "
            f"{item.get('status')} "
            f"({item.get('indexed_count', 0)} chunks)"
        )


    print("\nRAG QUESTION ANSWER:")

    for item in result.get("rag_results", []):
        print("Method:", item.get("answer_method"))
        print("Status:", item.get("status"))
        print("Answer:", item.get("answer"))
        print("Source references:", item.get("source_references", []))


if __name__ == "__main__":
    main()
