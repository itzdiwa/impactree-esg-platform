from agents.evidence_extractor import (
    extract_pdf_evidence,
    extract_docx_evidence,
    extract_excel_evidence,
)

from agents.conflict_detector import detect_conflicts


def main():
    # Extract evidence from the actual sample documents.
    pdf_result = extract_pdf_evidence(
        "data/uploads/sample_esg_report.pdf"
    )

    docx_result = extract_docx_evidence(
        "data/uploads/sample_esg_report.docx"
    )

    excel_result = extract_excel_evidence(
        "data/uploads/sample_esg_data.xlsx"
    )

    # Combine all extracted evidence records.
    all_records = (
        pdf_result["evidence_records"]
        + docx_result["evidence_records"]
        + excel_result["evidence_records"]
    )

    print("=" * 60)
    print("REAL DOCUMENT EVIDENCE")
    print("=" * 60)

    print(f"PDF records:   {pdf_result['total_evidence_records']}")
    print(f"DOCX records:  {docx_result['total_evidence_records']}")
    print(f"Excel records: {excel_result['total_evidence_records']}")
    print(f"Total records: {len(all_records)}")

    # Run conflict detection.
    result = detect_conflicts(all_records)

    print("\n" + "=" * 60)
    print("CONFLICT DETECTION RESULTS")
    print("=" * 60)

    for key, value in result["summary"].items():
        print(f"{key.replace('_', ' ').title()}: {value}")

    print("\n" + "=" * 60)
    print("DETAILED COMPARISONS")
    print("=" * 60)

    for item in result["comparisons"]:
        print(f"\nMetric: {item['metric']}")
        print(f"Period: {item['reporting_period']}")
        print(f"Unit: {item['unit']}")
        print(f"Context: {item['context']}")
        print(f"Values: {item['values']}")
        print(f"Sources: {item['sources']}")
        print(f"Status: {item['status']}")
        print(f"Requires review: {item['requires_review']}")

    print("\nReal document integration test completed.")


if __name__ == "__main__":
    main()