
from extraction.docx_extractor import extract_docx

DOCX_PATH = "data/uploads/sample_esg_report.docx"

try:
    result = extract_docx(DOCX_PATH)

    print("\n========== DOCX EXTRACTION RESULTS ==========")
    print("Filename:", result["filename"])
    print("Total Paragraphs:", result["total_paragraphs"])
    print("Total Tables:", result["total_tables"])
    print("Total Characters:", result["total_characters"])
    print("Status:", result["status"])

    print("\n========== EXTRACTED PARAGRAPHS ==========")

    for paragraph in result["paragraphs"]:
        print(paragraph["text"])

    print("\n========== EXTRACTED TABLES ==========")

    for table in result["tables"]:
        print("Table:", table["table_number"])

        for row in table["rows"]:
            print(row)

except Exception as error:
    print("Extraction Error:", error)
