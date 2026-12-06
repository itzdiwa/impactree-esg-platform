
import json
from datetime import datetime
from pathlib import Path
from typing import Any


def safe_value(value: Any) -> str:
    """Convert values into readable report text."""
    if value is None:
        return "Not available"

    if isinstance(value, float):
        return f"{value:.2f}"

    return str(value)


def get_list(data: Any, *keys: str) -> list:
    """Safely retrieve a list from a dictionary."""
    if not isinstance(data, dict):
        return []

    for key in keys:
        value = data.get(key)

        if isinstance(value, list):
            return value

    return []


def build_esg_report(state: dict) -> dict:
    """Build a structured ESG report from workflow results."""

    evidence_records = state.get("evidence_records", [])
    calculations = state.get("calculation_results", {})
    conflicts = state.get("conflict_results", {})
    verification = state.get("verification_results", {})
    rag_results = state.get("rag_results", [])
    extraction_results = state.get("extraction_results", [])
    classifications = state.get("esg_classification", {})
    compliance = state.get("compliance_results", {})

    if not isinstance(compliance, dict):
        compliance = {}

    if not isinstance(evidence_records, list):
        evidence_records = []

    if not isinstance(calculations, dict):
        calculations = {}

    if not isinstance(conflicts, dict):
        conflicts = {}

    if not isinstance(verification, dict):
        verification = {}

    if not isinstance(rag_results, list):
        rag_results = []

    if not isinstance(extraction_results, list):
        extraction_results = []

    if not isinstance(classifications, dict):
        classifications = {}

    generated_at = datetime.now().astimezone().isoformat(
        timespec="seconds"
    )

    calculation_items = get_list(
        calculations, "calculations", "results"
    )

    conflict_items = get_list(
        conflicts, "comparisons", "results"
    )

    passed_checks = get_list(
        verification, "passed"
    )

    warnings = get_list(
        verification, "warnings"
    )

    failed_checks = get_list(
        verification, "failed_checks"
    )

    conflict_summary = conflicts.get("summary", {})
    calculation_summary = calculations.get("summary", {})

    if not isinstance(conflict_summary, dict):
        conflict_summary = {}

    if not isinstance(calculation_summary, dict):
        calculation_summary = {}

    report = {
        "report_title": "ESG Sustainability Analysis Report",
        "generated_at": generated_at,
        "workflow_status": state.get("status", "unknown"),
        "executive_summary": {
            "documents_processed": len(extraction_results),
            "evidence_records_extracted": len(evidence_records),
            "calculations_successful": calculation_summary.get(
                "successful", 0
            ),
            "confirmed_conflicts": conflict_summary.get(
                "conflicts", 0
            ),
            "verification_status": verification.get(
                "overall_status", "not_available"
            ),
        },
        "document_processing": extraction_results,
        "esg_classification": classifications,
        "evidence_records": evidence_records,
        "calculations": calculation_items,
        "calculation_summary": calculation_summary,
        "conflict_summary": conflict_summary,
        "conflict_details": conflict_items,
        "rag_results": rag_results,
        "verification": {
            "overall_status": verification.get(
                "overall_status", "not_available"
            ),
            "passed": passed_checks,
            "warnings": warnings,
            "failed_checks": failed_checks,
            "summary": verification.get("summary", {}),
        },
        "limitations": [
            "This report is generated from the documents supplied "
            "to the platform.",
            "Extracted information has not been independently audited.",
            "Missing evidence must not automatically be interpreted "
            "as non-compliance.",
            "Items requiring review should be checked by a qualified "
            "ESG reviewer.",
        ],
        "compliance": compliance,
    }

    return report


def format_markdown_report(report: dict) -> str:
    """Convert the structured ESG report into Markdown."""

    summary = report.get("executive_summary", {})
    verification = report.get("verification", {})

    lines = [
        "# ESG Sustainability Analysis Report",
        "",
        f"**Generated:** {report.get('generated_at')}",
        f"**Workflow Status:** {report.get('workflow_status')}",
        "",
        "## 1. Executive Summary",
        "",
        f"- Documents processed: "
        f"{summary.get('documents_processed', 0)}",
        f"- Evidence records extracted: "
        f"{summary.get('evidence_records_extracted', 0)}",
        f"- Successful calculations: "
        f"{summary.get('calculations_successful', 0)}",
        f"- Confirmed conflicts: "
        f"{summary.get('confirmed_conflicts', 0)}",
        f"- Verification status: "
        f"{summary.get('verification_status', 'Not available')}",
        "",
        "## 2. Document Processing",
        "",
    ]

    for document in report.get("document_processing", []):
        if isinstance(document, dict):
            lines.append(
                f"- **{document.get('filename', 'Unknown file')}**: "
                f"{document.get('status', 'Unknown status')}"
            )

    lines.extend([
        "",
        "## 3. ESG Classification",
        "",
    ])

    classifications = report.get("esg_classification", {})

    if isinstance(classifications, dict):
        for filename, details in classifications.items():
            lines.append(f"### {filename}")

            if isinstance(details, dict):
                categories = details.get("categories", {})

                if isinstance(categories, dict):
                    for category, count in categories.items():
                        lines.append(f"- {category}: {count}")

    lines.extend([
        "",
        "## 4. ESG Calculations",
        "",
    ])

    calculation_summary = report.get("calculation_summary", {})

    lines.append(
        f"Successful calculations: "
        f"{calculation_summary.get('successful', 0)}"
    )
    lines.append("")

    for item in report.get("calculations", []):
        if not isinstance(item, dict):
            continue

        name = item.get(
            "metric",
            item.get("name", "ESG Metric")
        )

        value = item.get("value", "Not available")
        unit = item.get("unit", "")
        period = item.get("reporting_period", "")

        lines.append(
            f"- **{name}** ({period}): "
            f"{safe_value(value)} {unit}"
        )

    lines.extend([
        "",
        "## 5. Conflict Detection",
        "",
    ])

    conflict_summary = report.get("conflict_summary", {})

    for key in (
        "total_comparisons",
        "single_source",
        "corroborated",
        "conflicts",
        "requires_review",
    ):
        lines.append(
            f"- {key.replace('_', ' ').title()}: "
            f"{conflict_summary.get(key, 0)}"
        )

    lines.extend([
        "",
        "## 6. Verification Results",
        "",
        f"**Overall status:** "
        f"{verification.get('overall_status', 'Not available')}",
        "",
        f"Passed checks: {len(verification.get('passed', []))}",
        f"Warnings: {len(verification.get('warnings', []))}",
        f"Failed checks: "
        f"{len(verification.get('failed_checks', []))}",
        "",
    ])

    for warning in verification.get("warnings", []):
        lines.append(f"- WARNING: {safe_value(warning)}")

    for failure in verification.get("failed_checks", []):
        lines.append(f"- FAILED: {safe_value(failure)}")

        # ESG Disclosure Completeness
    lines.extend([
        "",
        "## 7. ESG Disclosure Completeness",
        "",
    ])

    compliance = report.get("compliance", {})
    compliance_summary = compliance.get("summary", {})

    lines.append(
        f"- Expected metrics: "
        f"{compliance_summary.get('total_expected_metrics', 0)}"
    )
    lines.append(
        f"- Disclosed metrics: "
        f"{compliance_summary.get('disclosed_metrics', 0)}"
    )
    lines.append(
        f"- Missing disclosures: "
        f"{compliance_summary.get('missing_disclosures', 0)}"
    )
    lines.append(
        f"- Completeness: "
        f"{compliance_summary.get('disclosure_completeness_percent', 0)}%"
    )

    for item in compliance.get("missing", []):
        lines.append(
            f"- MISSING DISCLOSURE: {item.get('metric', 'Unknown')}"
        )

    for item in compliance.get("review_required", []):
        lines.append(
            f"- MANUAL REVIEW: {item.get('metric', 'Unknown')} "
            f"- {item.get('reason', 'Review required')}"
        )

    lines.append(f"- {compliance.get('disclaimer', '')}")

    # Evidence Lineage
    lines.extend([
        "",
        "## 8. Evidence Lineage",
        "",
    ])

    for record in report.get("evidence_records", []):
        if not isinstance(record, dict):
            continue

        source = record.get("source", {})

        if not isinstance(source, dict):
            source = {}

        filename = source.get(
            "filename",
            record.get("source_filename", "Unknown source")
        )

        location_parts = []

        for field in (
            "sheet_name",
            "page_number",
            "table_number",
            "row_number",
            "paragraph_number",
        ):
            if source.get(field) is not None:
                location_parts.append(
                    f"{field.replace('_', ' ')}: {source[field]}"
                )

        location = ", ".join(location_parts) or "Location unavailable"

        lines.append(
            f"- **{record.get('metric', 'Unknown metric')}**: "
            f"{filename} ({location})"
        )

    lines.extend([
        "",
        "## 9. Limitations and Review Notes",
        "",
    ])

    for limitation in report.get("limitations", []):
        lines.append(f"- {limitation}")

    lines.extend([
        "",
        "---",
        "*Automatically generated by the Impactree ESG "
        "Sustainability Intelligence Platform.*",
    ])

    return "\n".join(lines)


def save_esg_report(
    report: dict,
    output_dir: str = "data/reports"
) -> dict:
    """Save JSON and Markdown versions of the ESG report."""

    output_path = Path(output_dir)
    output_path.mkdir(parents=True, exist_ok=True)

    json_path = output_path / "ESG_Analysis_Report.json"
    markdown_path = output_path / "ESG_Analysis_Report.md"

    with open(json_path, "w", encoding="utf-8") as file:
        json.dump(
            report,
            file,
            indent=4,
            ensure_ascii=False,
            default=str,
        )

    markdown_content = format_markdown_report(report)

    with open(markdown_path, "w", encoding="utf-8") as file:
        file.write(markdown_content)

    return {
        "status": "success",
        "json_path": str(json_path),
        "markdown_path": str(markdown_path),
    }
