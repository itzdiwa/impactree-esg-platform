
from extraction.pdf_extractor import extract_pdf

file_path = "data/uploads/sample_esg_report.pdf"

result = extract_pdf(file_path)

for page in result["pages"]:
    print("\n" + "=" * 60)
    print("PAGE:", page["page_number"])
    print("=" * 60)

    for line_number, line in enumerate(
        page["text"].splitlines(),
        start=1
    ):
        print(f"{line_number}: {line}")
