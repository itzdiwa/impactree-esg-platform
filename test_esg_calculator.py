from agents.evidence_extractor import extract_excel_evidence
from calculations.esg_calculator import run_esg_calculations


def main():
    # Extract real evidence from the Excel sample.
    result = extract_excel_evidence(
        "data/uploads/sample_esg_data.xlsx"
    )

    evidence_records = result["evidence_records"]

    # Run the calculation engine.
    calculation_result = run_esg_calculations(evidence_records)

    print("=" * 60)
    print("ESG CALCULATION ENGINE")
    print("=" * 60)

    print(f"Evidence records: {len(evidence_records)}")

    print("\nSUMMARY")
    for key, value in calculation_result["summary"].items():
        print(f"{key.replace('_', ' ').title()}: {value}")

    print("\nCALCULATION RESULTS")

    for item in calculation_result["calculations"]:
        print("\n" + "-" * 50)
        print(f"Metric: {item['metric']}")
        print(f"Period: {item.get('reporting_period', item.get('current_period'))}")
        print(f"Value: {item['value']}")
        print(f"Unit: {item['unit']}")
        print(f"Status: {item['status']}")

        if item.get("formula"):
            print(f"Formula: {item['formula']}")

        if item.get("interpretation"):
            print(f"Interpretation: {item['interpretation']}")

    print("\nESG calculation test completed.")


if __name__ == "__main__":
    main()