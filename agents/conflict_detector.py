from collections import defaultdict
import re


def canonicalize_metric(metric: str, unit: str = "") -> str:
    """
    Normalize metric names so compatible labels can be compared.
    Do not combine aggregate metrics with individual Scope metrics.
    """
    normalized = re.sub(r"\s+", " ", str(metric).strip().lower())

    # Treat these as equivalent only when the unit indicates a percentage.
    if normalized == "renewable energy" and unit.strip() == "%":
        return "renewable energy share"

    return normalized


def get_reporting_context(record: dict) -> str:
    """
    Identify an explicitly stated reporting boundary.
    Unknown context is kept separate from an explicit boundary.
    """
    source = record.get("source", {})

    text = " ".join([
        str(record.get("metric_text", "")),
        str(source.get("metric_text", "")),
    ]).lower()

    if "cloud hosting" in text:
        return "cloud hosting"

    if "manufacturing" in text:
        return "manufacturing"

    if "office operations" in text:
        return "office operations"

    return "unspecified"


def get_source_name(record: dict) -> str:
    source = record.get("source", {})
    return str(source.get("filename", "unknown source"))


def detect_conflicts(evidence_records: list[dict]) -> dict:
    """
    Compare evidence records by metric and reporting period.

    Possible outcomes:
    - single_source: only one source reports the metric
    - corroborated: multiple sources report the same value
    - conflict: sources report different values
    - unit_mismatch: records use different units
    - context_mismatch: records have different reporting boundaries
    """

    grouped_records = defaultdict(list)

    for record in evidence_records:
        metric = record.get("metric")
        period = record.get("reporting_period")
        value = record.get("value")
        unit = str(record.get("unit") or "").strip()

        if not metric or not period or value is None:
            continue

        canonical_metric = canonicalize_metric(metric, unit)

        key = (canonical_metric, str(period).strip())
        grouped_records[key].append(record)

    results = []

    for (metric, period), records in grouped_records.items():

        # Partition by reporting context first.
        context_groups = defaultdict(list)

        for record in records:
            context = get_reporting_context(record)
            context_groups[context].append(record)

        contexts = list(context_groups.keys())
        context_mismatch = len(contexts) > 1

        for context, context_records in context_groups.items():

            # Then partition by unit.
            unit_groups = defaultdict(list)

            for record in context_records:
                unit = str(record.get("unit") or "").strip()
                unit_groups[unit].append(record)

            units = list(unit_groups.keys())
            unit_mismatch = len(units) > 1

            for unit, unit_records in unit_groups.items():

                distinct_values = {
                    float(record["value"])
                    for record in unit_records
                }

                source_names = sorted({
                    get_source_name(record)
                    for record in unit_records
                })

                if len(distinct_values) > 1:
                    status = "conflict"
                elif len(source_names) > 1:
                    status = "corroborated"
                else:
                    status = "single_source"

                results.append({
                    "metric": metric,
                    "reporting_period": period,
                    "unit": unit,
                    "context": context,
                    "values": sorted(distinct_values),
                    "sources": source_names,
                    "record_count": len(unit_records),
                    "status": status,
                    "context_mismatch": context_mismatch,
                    "unit_mismatch": unit_mismatch,
                    "requires_review": (
                        status == "conflict"
                        or context_mismatch
                        or unit_mismatch
                    ),
                })

    summary = {
        "total_comparisons": len(results),
        "single_source": sum(
            item["status"] == "single_source" for item in results
        ),
        "corroborated": sum(
            item["status"] == "corroborated" for item in results
        ),
        "conflicts": sum(
            item["status"] == "conflict" for item in results
        ),
        "requires_review": sum(
            item["requires_review"] for item in results
        ),
    }

    return {
        "summary": summary,
        "comparisons": results,
        "status": "success",
    }