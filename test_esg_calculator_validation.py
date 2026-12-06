from calculations.esg_calculator import (
    get_unique_value,
    calculate_percentage_change,
    calculate_women_employee_representation,
)


def make_record(metric, value, unit, period="FY2025", filename="test.xlsx"):
    return {
        "metric": metric,
        "value": value,
        "unit": unit,
        "reporting_period": period,
        "source": {"filename": filename},
    }


def test_missing_data():
    result = get_unique_value(
        [], "Scope 1 Emissions", "FY2025", "tCO2e"
    )

    assert result["status"] == "missing"
    assert result["value"] is None
    print("PASS: Missing data")


def test_conflicting_data():
    records = [
        make_record("Scope 1 Emissions", 85, "tCO2e", filename="a.xlsx"),
        make_record("Scope 1 Emissions", 90, "tCO2e", filename="b.xlsx"),
    ]

    result = get_unique_value(
        records, "Scope 1 Emissions", "FY2025", "tCO2e"
    )

    assert result["status"] == "conflict"
    assert result["value"] is None
    print("PASS: Conflicting data")


def test_zero_baseline():
    result = calculate_percentage_change(0, 100)

    assert result["status"] == "undefined_zero_baseline"
    assert result["value"] is None
    print("PASS: Zero baseline")


def test_invalid_workforce_data():
    records = [
        make_record("Women Employees", 120, "employees"),
        make_record("Total Employees", 100, "employees"),
    ]

    result = calculate_women_employee_representation(
        records, "FY2025"
    )

    assert result["status"] == "invalid_input_values"
    assert result["value"] is None
    print("PASS: Invalid workforce data")


def test_valid_duplicate_evidence():
    records = [
        make_record("Scope 1 Emissions", 85, "tCO2e", filename="a.xlsx"),
        make_record("Scope 1 Emissions", 85, "tCO2e", filename="b.pdf"),
    ]

    result = get_unique_value(
        records, "Scope 1 Emissions", "FY2025", "tCO2e"
    )

    assert result["status"] == "success"
    assert result["value"] == 85
    assert len(result["sources"]) == 2
    print("PASS: Matching duplicate evidence")


if __name__ == "__main__":
    test_missing_data()
    test_conflicting_data()
    test_zero_baseline()
    test_invalid_workforce_data()
    test_valid_duplicate_evidence()

    print("\nAll calculation validation tests passed!")