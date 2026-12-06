
import re
from typing import Any


# Internal MVP disclosure checklist.
# These are review indicators, not legal requirements.
EXPECTED_METRICS = {
    "Environmental": [
        "Scope 1 GHG Emissions",
        "Scope 2 GHG Emissions",
        "Scope 3 GHG Emissions",
        "Electricity Consumption",
        "Renewable Energy Share",
    ],
    "Social": [
        "Employee Retention",
        "Women Leadership & Technical Roles",
        "Total Employees",
        "Women Employees",
    ],
    "Governance": [
        "Independent Board Representation",
    ],
}


# Alternative names that may appear in uploaded documents.
# Each alias maps to one expected checklist metric.
METRIC_ALIASES = {
    "Scope 1 GHG Emissions": [
        "Scope 1 GHG Emissions",
        "Scope 1 Emissions",
        "Scope 1 Greenhouse Gas Emissions",
    ],
    "Scope 2 GHG Emissions": [
        "Scope 2 GHG Emissions",
        "Scope 2 Emissions",
        "Scope 2 Greenhouse Gas Emissions",
    ],
    "Scope 3 GHG Emissions": [
        "Scope 3 GHG Emissions",
        "Scope 3 Emissions",
        "Scope 3 Greenhouse Gas Emissions",
    ],
    "Electricity Consumption": [
        "Electricity Consumption",
        "Electricity Usage",
        "Power Consumption",
    ],
    "Renewable Energy Share": [
        "Renewable Energy Share",
        "Renewable Energy Percentage",
        "Renewable Electricity Share",
        "Renewable Energy",
    ],
    "Employee Retention": [
        "Employee Retention",
        "Employee Retention Rate",
        "Staff Retention",
        "Staff Retention Rate",
    ],
    "Women Leadership & Technical Roles": [
        "Women Leadership & Technical Roles",
        "Women Leadership and Technical Roles",
        "Women in Leadership & Technical Roles",
        "Women in Leadership and Technical Roles",
    ],
    "Total Employees": [
        "Total Employees",
        "Employee Count",
        "Total Workforce",
        "Workforce Size",
    ],
    "Women Employees": [
        "Women Employees",
        "Female Employees",
        "Number of Women Employees",
    ],
    "Independent Board Representation": [
        "Independent Board Representation",
        "Independent Directors",
        "Independent Board Members",
        "Percentage of Independent Directors",
    ],
}


def normalize_metric(metric: str) -> str:
    """Normalize metric names for consistent comparison."""

    value = str(metric).lower()
    value = value.replace("&", " and ")
    value = re.sub(r"[^a-z0-9]+", " ", value)

    return " ".join(value.split())


def build_alias_lookup() -> dict[str, str]:
    """Create a lookup from normalized aliases to expected metrics."""

    lookup = {}

    for expected_metric, aliases in METRIC_ALIASES.items():
        for alias in aliases:
            lookup[normalize_metric(alias)] = expected_metric

    return lookup


ALIAS_LOOKUP = build_alias_lookup()


def evaluate_disclosures(
    evidence_records: list[dict[str, Any]],
    conflict_results: dict[str, Any] | None = None,
) -> dict[str, Any]:
    """
    Evaluate ESG disclosure completeness using extracted evidence.

    Alternative metric names are matched through explicit aliases.

    Missing evidence is not automatically considered non-compliance.
    """

    if not isinstance(evidence_records, list):
        evidence_records = []

    if not isinstance(conflict_results, dict):
        conflict_results = {}

    disclosed_metrics = {
        metric: []
        for metrics in EXPECTED_METRICS.values()
        for metric in metrics
    }

    # Match extracted evidence to the expected checklist metrics.
    for record in evidence_records:

        if not isinstance(record, dict):
            continue

        metric = record.get("metric")

        if not metric:
            continue

        normalized = normalize_metric(metric)
        expected_metric = ALIAS_LOOKUP.get(normalized)

        if expected_metric:
            disclosed_metrics[expected_metric].append(record)

    disclosed = []
    missing = []
    review_required = []

    # Evaluate every expected metric.
    for category, metrics in EXPECTED_METRICS.items():

        for metric in metrics:

            records = disclosed_metrics.get(metric, [])

            if not records:
                missing.append({
                    "category": category,
                    "metric": metric,
                    "status": "missing_disclosure",
                    "message": (
                        "No matching evidence was found in "
                        "the uploaded documents."
                    ),
                })
                continue

            disclosed.append({
                "category": category,
                "metric": metric,
                "status": "disclosed",
                "evidence_count": len(records),
                "reporting_periods": sorted({
                    str(record.get("reporting_period"))
                    for record in records
                    if record.get("reporting_period") is not None
                }),
            })

    # Identify evidence conflicts requiring manual review.
    conflict_summary = conflict_results.get("summary", {})

    if not isinstance(conflict_summary, dict):
        conflict_summary = {}

    comparisons = conflict_results.get("comparisons", [])

    if not isinstance(comparisons, list):
        comparisons = []

    for comparison in comparisons:

        if not isinstance(comparison, dict):
            continue

        status = str(comparison.get("status", "")).lower()

        if status in ("conflict", "requires_review"):

            review_required.append({
                "metric": comparison.get(
                    "metric", "Unknown metric"
                ),
                "status": "manual_review_required",
                "reason": (
                    comparison.get("reason")
                    or comparison.get("message")
                    or "Evidence requires manual investigation."
                ),
            })

    total_expected = sum(
        len(metrics)
        for metrics in EXPECTED_METRICS.values()
    )

    total_disclosed = len(disclosed)
    total_missing = len(missing)

    completeness = (
        round(total_disclosed / total_expected * 100, 2)
        if total_expected else 0
    )

    return {
        "status": "completed",
        "assessment_type": "disclosure_completeness_review",
        "summary": {
            "total_expected_metrics": total_expected,
            "disclosed_metrics": total_disclosed,
            "missing_disclosures": total_missing,
            "items_requiring_review": len(review_required),
            "disclosure_completeness_percent": completeness,
            "confirmed_conflicts": conflict_summary.get(
                "conflicts", 0
            ),
        },
        "disclosed": disclosed,
        "missing": missing,
        "review_required": review_required,
        "disclaimer": (
            "This is an automated disclosure-completeness review "
            "based on the supplied documents and internal checklist. "
            "Missing disclosures do not establish legal non-compliance. "
            "Manual review against the applicable reporting framework "
            "is required."
        ),
    }
