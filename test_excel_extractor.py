
from extraction.excel_extractor import extract_excel

EXCEL_PATH = "data/uploads/sample_esg_data.xlsx"

try:
    result = extract_excel(EXCEL_PATH)

    print("\n========== EXCEL EXTRACTION RESULTS ==========")
    print("Filename:", result["filename"])
    print("Total Sheets:", result["total_sheets"])
    print("Total Rows:", result["total_rows"])
    print("Status:", result["status"])

    for sheet in result["sheets"]:

        print(f"\n========== SHEET: {sheet['sheet_name']} ==========")

        for row in sheet["rows"]:
            print(
                f"Row {row['row_number']}: "
                f"{row['values']}"
            )

    print("\n========== EXTRACTION COMPLETED ==========")

except Exception as error:
    print("Extraction Error:", error)
