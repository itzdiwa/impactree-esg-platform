
from openpyxl import load_workbook
from pathlib import Path


def extract_excel(file_path: str) -> dict:
    """
    Extract data from all worksheets in an Excel workbook.
    Preserves sheet names, row numbers, and cell values.
    """

    path = Path(file_path)

    if not path.exists():
        raise FileNotFoundError(f"Excel file not found: {file_path}")

    if path.suffix.lower() not in [".xlsx", ".xlsm"]:
        raise ValueError(
            "Unsupported file format. Expected XLSX or XLSM."
        )

    try:
        workbook = load_workbook(
            filename=path,
            data_only=True,
            read_only=True
        )

        sheets = []
        full_text = []

        for worksheet in workbook.worksheets:

            rows = []

            for row_number, row in enumerate(
                worksheet.iter_rows(values_only=True),
                start=1
            ):
                values = [
                    str(value).strip() if value is not None else ""
                    for value in row
                ]

                if any(values):
                    rows.append({
                        "row_number": row_number,
                        "values": values
                    })

                    full_text.append(
                        f"Sheet: {worksheet.title} | "
                        f"Row {row_number}: "
                        + " | ".join(values)
                    )

            sheets.append({
                "sheet_name": worksheet.title,
                "total_rows": len(rows),
                "rows": rows
            })

        workbook.close()

        return {
            "filename": path.name,
            "file_type": "EXCEL",
            "total_sheets": len(sheets),
            "total_rows": sum(
                sheet["total_rows"] for sheet in sheets
            ),
            "full_text": "\n".join(full_text),
            "sheets": sheets,
            "status": "success"
        }

    except Exception as error:
        raise RuntimeError(
            f"Excel extraction failed: {error}"
        ) from error
