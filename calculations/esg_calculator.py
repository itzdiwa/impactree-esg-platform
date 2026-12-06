from collections import defaultdict


def find_metric_records(
    evidence_records: list[dict],
    metric: str,
    period: str,
    unit: str | None = None,
) -> list[dict]:
    """Find evidence records for a metric and reporting period."""

    matches = []

    for record in evidence_records:
        if (
            str(record.get("metric", "")).strip().lower()
            == metric.strip().lower()
            and str(record.get("reporting_period", "")).strip().lower()
            == period.strip().lower()
        ):
            if unit is None or str(record.get("unit", "")).strip().lower() == unit.lower():
                matches.append(record)

    return matches


def get_unique_value(
    evidence_records: list[dict],
    metric: str,
    period: str,
    unit: str,
) -> dict:
    """
    Return a value only when matching evidence is unambiguous.
    Different source values are not silently averaged or selected.
    """

    matches = find_metric_records(
        evidence_records, metric, period, unit
    )

    if not matches:
        return {
            "status": "missing",
            "value": None,
            "sources": [],
        }

    values = {float(record["value"]) for record in matches}

    if len(values) > 1:
        return {
            "status": "conflict",
            "value": None,
            "sources": [
                record.get("source", {}).get("filename", "unknown")
                for record in matches
            ],
        }

    return {
        "status": "success",
        "value": next(iter(values)),
        "sources": [
            {
                "filename": record.get("source", {}).get(
                    "filename", "unknown"
                ),
                "location": record.get("source", {}),
            }
            for record in matches
        ],
    }


def calculate_total_ghg_emissions(
    evidence_records: list[dict],
    period: str,
) -> dict:
    """Calculate Scope 1 + Scope 2 emissions in tCO2e."""

    scope1 = get_unique_value(
        evidence_records, "Scope 1 Emissions", period, "tCO2e"
    )

    scope2 = get_unique_value(
        evidence_records, "Scope 2 Emissions", period, "tCO2e"
    )

    if scope1["status"] != "success" or scope2["status"] != "success":
        return {
            "metric": "Total Scope 1 & 2 GHG Emissions",
            "reporting_period": period,
            "unit": "tCO2e",
            "value": None,
            "status": "incomplete_or_ambiguous",
            "inputs": {
                "scope_1": scope1,
                "scope_2": scope2,
            },
        }

    total = scope1["value"] + scope2["value"]

    return {
        "metric": "Total Scope 1 & 2 GHG Emissions",
        "reporting_period": period,
        "unit": "tCO2e",
        "value": round(total, 2),
        "formula": "Scope 1 emissions + Scope 2 emissions",
        "status": "calculated",
        "inputs": {
            "scope_1": scope1,
            "scope_2": scope2,
        },
    }


def calculate_percentage_change(
    previous_value: float,
    current_value: float,
) -> dict:
    """Calculate percentage change from a previous to current value."""

    if previous_value == 0:
        return {
            "value": None,
            "status": "undefined_zero_baseline",
        }

    change = (
        (current_value - previous_value)
        / abs(previous_value)
    ) * 100

    return {
        "value": round(change, 2),
        "status": "calculated",
        "formula": "((Current - Previous) / Previous) * 100",
    }


def calculate_year_over_year_change(
    evidence_records: list[dict],
    metric: str,
    previous_period: str,
    current_period: str,
    unit: str,
) -> dict:
    """Calculate year-over-year change for an evidence-based metric."""

    previous = get_unique_value(
        evidence_records, metric, previous_period, unit
    )

    current = get_unique_value(
        evidence_records, metric, current_period, unit
    )

    if previous["status"] != "success" or current["status"] != "success":
        return {
            "metric": metric,
            "previous_period": previous_period,
            "current_period": current_period,
            "unit": unit,
            "value": None,
            "status": "incomplete_or_ambiguous",
            "inputs": {
                "previous": previous,
                "current": current,
            },
        }

    result = calculate_percentage_change(
        previous["value"], current["value"]
    )

    return {
        "metric": metric,
        "previous_period": previous_period,
        "current_period": current_period,
        "unit": "%",
        "value": result["value"],
        "formula": result.get("formula"),
        "status": result["status"],
        "interpretation": (
            "decrease" if result["value"] < 0
            else "increase" if result["value"] > 0
            else "no change"
        ),
        "source_unit": unit,
        "inputs": {
            "previous": previous,
            "current": current,
        },
    }


def calculate_women_employee_representation(
    evidence_records: list[dict],
    period: str,
) -> dict:
    """Calculate women employees as a percentage of total employees."""

    women = get_unique_value(
        evidence_records, "Women Employees", period, "employees"
    )

    total = get_unique_value(
        evidence_records, "Total Employees", period, "employees"
    )

    if women["status"] != "success" or total["status"] != "success":
        return {
            "metric": "Women Employee Representation",
            "reporting_period": period,
            "unit": "%",
            "value": None,
            "status": "incomplete_or_ambiguous",
            "inputs": {
                "women_employees": women,
                "total_employees": total,
            },
        }

    if total["value"] <= 0:
        return {
            "metric": "Women Employee Representation",
            "reporting_period": period,
            "unit": "%",
            "value": None,
            "status": "invalid_denominator",
            "inputs": {
                "women_employees": women,
                "total_employees": total,
            },
        }

    if women["value"] < 0 or women["value"] > total["value"]:
        return {
            "metric": "Women Employee Representation",
            "reporting_period": period,
            "unit": "%",
            "value": None,
            "status": "invalid_input_values",
            "inputs": {
                "women_employees": women,
                "total_employees": total,
            },
        }

    percentage = (women["value"] / total["value"]) * 100

    return {
        "metric": "Women Employee Representation",
        "reporting_period": period,
        "unit": "%",
        "value": round(percentage, 2),
        "formula": "(Women employees / Total employees) * 100",
        "status": "calculated",
        "inputs": {
            "women_employees": women,
            "total_employees": total,
        },
    }


def run_esg_calculations(
    evidence_records: list[dict],
    previous_period: str = "FY 2024",
    current_period: str = "FY 2025",
) -> dict:
    """Run the initial set of deterministic ESG calculations."""

    calculations = []

    # Total emissions for both reporting periods.
    calculations.append(
        calculate_total_ghg_emissions(
            evidence_records, previous_period
        )
    )

    calculations.append(
        calculate_total_ghg_emissions(
            evidence_records, current_period
        )
    )

    # Year-over-year emissions change.
    previous_total = calculate_total_ghg_emissions(
        evidence_records, previous_period
    )

    current_total = calculate_total_ghg_emissions(
        evidence_records, current_period
    )

    if (
        previous_total["status"] == "calculated"
        and current_total["status"] == "calculated"
    ):
        emissions_change = calculate_percentage_change(
            previous_total["value"],
            current_total["value"],
        )

        calculations.append({
            "metric": "Total Scope 1 & 2 GHG Emissions YoY Change",
            "previous_period": previous_period,
            "current_period": current_period,
            "unit": "%",
            "value": emissions_change["value"],
            "formula": emissions_change["formula"],
            "status": emissions_change["status"],
            "interpretation": (
                "decrease" if emissions_change["value"] < 0
                else "increase" if emissions_change["value"] > 0
                else "no change"
            ),
            "inputs": {
                "previous_total": previous_total,
                "current_total": current_total,
            },
        })

    # Electricity consumption year-over-year change.
    calculations.append(
        calculate_year_over_year_change(
            evidence_records,
            "Electricity Consumption",
            previous_period,
            current_period,
            "kWh",
        )
    )

    # Workforce representation for both periods.
    calculations.append(
        calculate_women_employee_representation(
            evidence_records, previous_period
        )
    )

    calculations.append(
        calculate_women_employee_representation(
            evidence_records, current_period
        )
    )

    summary = {
        "total_calculations": len(calculations),
        "successful": sum(
            item["status"] == "calculated"
            for item in calculations
        ),
        "incomplete_or_ambiguous": sum(
            item["status"] == "incomplete_or_ambiguous"
            for item in calculations
        ),
        "other_issues": sum(
            item["status"] not in (
                "calculated",
                "incomplete_or_ambiguous",
            )
            for item in calculations
        ),
    }

    return {
        "summary": summary,
        "calculations": calculations,
        "status": "success",
    }