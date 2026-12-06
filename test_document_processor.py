
from extraction.document_processor import process_document

test_files = [
    "data/uploads/sample_esg_report.pdf",
    "data/uploads/sample_esg_report.docx",
    "data/uploads/sample_esg_data.xlsx"
]

for file_path in test_files:

    print("\n===================================")
    print("Testing:", file_path)
    print("===================================")

    try:
        result = process_document(file_path)

        print("Filename:", result["filename"])
        print("File Type:", result["file_type"])

        print(
            "Original Characters:",
            result["normalization_metadata"][
                "original_characters"
            ]
        )

        print(
            "Normalized Characters:",
            result["normalization_metadata"][
                "normalized_characters"
            ]
        )

        print("Extraction Status:", result["status"])

        print("\nNormalized Text Preview:")
        print(result["normalized_text"][:500])

        print("\nOriginal Text Preview:")
        print(result["original_text"][:500])

    except Exception as error:
        print("Error:", error)
