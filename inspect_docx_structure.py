
from extraction.document_processor import process_document
import pprint

file_path = "data/uploads/sample_esg_report.docx"

result = process_document(file_path)

extraction_data = result["extraction_data"]

print("\nDOCX DOCUMENT STRUCTURE")
print("=" * 60)

print("\nTOTAL PARAGRAPHS:")
print(extraction_data["total_paragraphs"])

print("\nTOTAL TABLES:")
print(extraction_data["total_tables"])

print("\nPARAGRAPHS:")
pprint.pp(extraction_data["paragraphs"])

print("\nTABLES:")
pprint.pp(extraction_data["tables"])
