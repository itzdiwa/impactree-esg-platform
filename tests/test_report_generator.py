import sys
from pathlib import Path

# Add project root to Python import path
PROJECT_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(PROJECT_ROOT))

from agents.report_generator import (
    build_esg_report,
    format_markdown_report,
    save_esg_report,
)

sample_state = {
    "status": "verification_completed",

    "extraction_results": [
        {"filename": "sample_esg_data.xlsx", "status": "success"},
        {"filename": "sample_esg_report.docx", "status": "success"},
    ],

    "esg_classification": {},

    "evidence_records": [
        {
            "metric": "Electricity Consumption",
            "value": 125000,
            "unit": "kWh",
            "reporting_period": "FY2025",
            "source": {
                "filename": "sample_esg_data.xlsx",
                "sheet_name": "Sheet1",
                "row_number": 2,
            },
        }
    ],

    "calculation_results": {
        "summary": {
            "total_calculations": 1,
            "successful": 1,
        },
        "calculations": [
            {
                "metric": "Electricity Consumption",
                "value": -10.71,
                "unit": "%",
                "reporting_period": "FY2025",
            }
        ],
    },

    "conflict_results": {
        "summary": {
            "total_comparisons": 1,
            "single_source": 0,
            "corroborated": 1,
            "conflicts": 0,
            "requires_review": 0,
        },
        "comparisons": [],
    },

    "verification_results": {
        "overall_status": "passed",
        "passed": ["Evidence validation passed"],
        "warnings": [],
        "failed_checks": [],
        "summary": {},
    },

    "rag_results": [],
}

report = build_esg_report(sample_state)

markdown = format_markdown_report(report)

saved_files = save_esg_report(
    report,
    output_dir="data/reports/test"
)

print("\nREPORT GENERATION TEST")
print("=" * 50)

print("Report title:", report["report_title"])
print("Documents processed:",
      report["executive_summary"]["documents_processed"])
print("Evidence records:",
      report["executive_summary"]["evidence_records_extracted"])
print("Verification status:",
      report["executive_summary"]["verification_status"])

print("\nSaved files:")
print(saved_files)

print("\nMarkdown preview:")
print(markdown[:1000])

print("\nTEST COMPLETED")
