
import sys
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(PROJECT_ROOT))

from compliance.compliance_checker import evaluate_disclosures


sample_evidence = [
    {
        "metric": "Electricity Consumption",
        "value": 125000,
        "unit": "kWh",
        "reporting_period": "FY2025",
    },
    {
        "metric": "Scope 1 GHG Emissions",
        "value": 85,
        "unit": "tCO2e",
        "reporting_period": "FY2025",
    },
    {
        "metric": "Scope 2 GHG Emissions",
        "value": 42,
        "unit": "tCO2e",
        "reporting_period": "FY2025",
    },
]

sample_conflicts = {
    "summary": {
        "conflicts": 0,
    },
    "comparisons": [],
}

result = evaluate_disclosures(
    sample_evidence,
    sample_conflicts,
)

print("\nCOMPLIANCE AGENT TEST")
print("=" * 50)

print("Assessment:", result["assessment_type"])
print("Summary:", result["summary"])

print("\nDISCLOSED METRICS:")
for item in result["disclosed"]:
    print("-", item["metric"], item["status"])

print("\nMISSING DISCLOSURES:")
for item in result["missing"]:
    print("-", item["metric"], item["status"])

print("\nITEMS REQUIRING REVIEW:")
for item in result["review_required"]:
    print("-", item)

print("\nTEST COMPLETED")

