from agents.conflict_detector import detect_conflicts


def make_record(
    metric,
    value,
    unit="%",
    period="FY2025",
    filename="report.pdf",
    metric_text="",
):
    return {
        "metric": metric,
        "value": value,
        "unit": unit,
        "reporting_period": period,
        "category": "Environmental",
        "metric_text": metric_text,
        "source": {
            "filename": filename,
            "metric_text": metric_text,
        },
        "status": "extracted",
    }


def run_test(name, records, expected_status):
    result = detect_conflicts(records)
    comparisons = result["comparisons"]

    assert len(comparisons) > 0, f"{name}: No comparison generated"

    actual_statuses = {
        item["status"] for item in comparisons
    }

    assert expected_status in actual_statuses, (
        f"{name}: Expected {expected_status}, "
        f"but got {actual_statuses}"
    )

    print(f"PASS: {name}")


def test_matching_values():
    records = [
        make_record(
            "Renewable Energy Share", 86,
            filename="report_a.pdf"
        ),
        make_record(
            "Renewable Energy Share", 86,
            filename="report_b.docx"
        ),
    ]

    run_test("Matching values", records, "corroborated")


def test_conflicting_values():
    records = [
        make_record(
            "Employee Retention Rate", 91,
            filename="report_a.pdf"
        ),
        make_record(
            "Employee Retention Rate", 94,
            filename="report_b.docx"
        ),
    ]

    run_test("Conflicting values", records, "conflict")


def test_unrelated_metrics():
    records = [
        make_record(
            "Employee Retention Rate", 94,
            filename="report_a.pdf"
        ),
        make_record(
            "Renewable Energy Share", 86,
            filename="report_b.pdf"
        ),
    ]

    result = detect_conflicts(records)

    assert len(result["comparisons"]) == 2
    assert result["summary"]["conflicts"] == 0

    print("PASS: Unrelated metrics")


def test_different_reporting_contexts():
    records = [
        make_record(
            "Renewable Energy Share",
            86,
            filename="report_a.pdf",
            metric_text="Renewable Energy Share (Cloud Hosting)",
        ),
        make_record(
            "Renewable Energy Share",
            90,
            filename="report_b.pdf",
            metric_text="Renewable Energy Share (Manufacturing)",
        ),
    ]

    result = detect_conflicts(records)

    assert all(
        item["context_mismatch"]
        for item in result["comparisons"]
    )

    assert result["summary"]["conflicts"] == 0
    assert result["summary"]["requires_review"] == 2

    print("PASS: Different reporting contexts require review")


def test_different_units():
    records = [
        make_record(
            "Electricity Consumption", 1200,
            unit="kWh",
            filename="report_a.xlsx",
        ),
        make_record(
            "Electricity Consumption", 1.2,
            unit="MWh",
            filename="report_b.xlsx",
        ),
    ]

    result = detect_conflicts(records)

    assert all(
        item["unit_mismatch"]
        for item in result["comparisons"]
    )

    assert result["summary"]["conflicts"] == 0
    assert result["summary"]["requires_review"] == 2

    print("PASS: Different units require review")


if __name__ == "__main__":
    test_matching_values()
    test_conflicting_values()
    test_unrelated_metrics()
    test_different_reporting_contexts()
    test_different_units()

    print("\nAll conflict detection tests passed!")