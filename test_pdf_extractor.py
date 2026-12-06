
from extraction.pdf_extractor import extract_pdf

PDF_PATH = "data/uploads/scanned_esg_report.pdf"

try:
    result = extract_pdf(PDF_PATH)

    print("\n========== PDF EXTRACTION RESULTS ==========")
    print("Filename:", result["filename"])
    print("File Type:", result["file_type"])
    print("Total Pages:", result["total_pages"])
    print("Total Characters:", result["total_characters"])
    print("Status:", result["status"])

    print("\n========== PAGE-WISE EXTRACTION ==========")

    for page in result["pages"]:
        print(f"\nPage {page['page_number']}")
        print("Characters:", page["character_count"])
        print("Text Preview:")
        print(page["text"][:500] or "[No extractable text]")

    print("\n========== EXTRACTION METHODS ==========")

    for page in result["pages"]:
        print(
            f"Page {page['page_number']}: "
            f"{page['extraction_method']}"
        )

    print("\n========== EXTRACTION COMPLETED ==========")

except Exception as error:
    print("Extraction Error:", error)
