
from agents.evidence_extractor import extract_excel_evidence

file_path = "data/uploads/sample_esg_data.xlsx"

print("\nESG NUMERICAL EVIDENCE EXTRACTION")
print("=" * 60)

result = extract_excel_evidence(file_path)

print("Filename:", result["filename"])
print("Total evidence records:", result["total_evidence_records"])
print("Status:", result["status"])

for record in result["evidence_records"]:
    print("\nMetric:", record["metric"])
    print("Value:", record["value"])
    print("Unit:", record["unit"])
    print("Reporting Period:", record["reporting_period"])
    print("Category:", record["category"])
    print("Source:", record["source"])
    print("Status:", record["status"])
