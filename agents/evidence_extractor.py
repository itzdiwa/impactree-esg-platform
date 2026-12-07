
import re
from pathlib import Path

from extraction.document_processor import process_document


# ============================================================
# COMMON ESG METRIC DEFINITIONS
# ============================================================

METRIC_DEFINITIONS = [
    {
        "metric": "Scope 1 & 2 GHG Emissions",
        "pattern": r"scope\s*1\s*&\s*2\s*ghg\s*emissions",
        "category": "Environmental",
        "unit": "tCO2e",
    },
    {
        "metric": "Scope 1 Emissions",
        "pattern": r"scope\s*1\s*(?:ghg\s*)?emissions",
        "category": "Environmental",
        "unit": "tCO2e",
    },
    {
        "metric": "Scope 2 Emissions",
        "pattern": r"scope\s*2\s*(?:ghg\s*)?emissions",
        "category": "Environmental",
        "unit": "tCO2e",
    },
    {
        "metric": "Scope 3 Emissions",
        "pattern": r"scope\s*3\s*(?:ghg\s*)?emissions",
        "category": "Environmental",
        "unit": "tCO2e",
    },
    {
        "metric": "Electricity Consumption",
        "pattern": r"electricity\s+consumption",
        "category": "Environmental",
        "unit": "kWh",
    },
    {
        "metric": "Renewable Energy Share",
        "pattern": r"renewable\s+energy\s+share",
        "category": "Environmental",
        "unit": "%",
    },
    {
        "metric": "Renewable Energy",
        "pattern": r"renewable\s+energy",
        "category": "Environmental",
        "unit": "%",
    },
    {
        "metric": "Employee Retention Rate",
        "pattern": r"employee\s+retention\s+rate",
        "category": "Social",
        "unit": "%",
    },
    {
        "metric": "Women in Leadership & Technical Roles",
        "pattern": r"women\s+in\s+leadership\s*&\s*technical\s+roles",
        "category": "Social",
        "unit": "%",
    },
    {
        "metric": "Independent Board Representation",
        "pattern": r"independent\s+board\s+representation",
        "category": "Governance",
        "unit": "%",
    },
    {
        "metric": "Total Employees",
        "pattern": r"total\s+employees",
        "category": "Social",
        "unit": "employees",
    },
    {
        "metric": "Women Employees",
        "pattern": r"women\s+employees",
        "category": "Social",
        "unit": "employees",
    },
]


# ============================================================
# COMMON HELPER FUNCTIONS
# ============================================================

def identify_metric(label: str):
    """Identify an ESG metric from its text label."""

    if not isinstance(label, str):
        return None

    # Definitions are ordered so combined Scope metrics
    # are checked before individual Scope metrics.
    for definition in METRIC_DEFINITIONS:

        if re.search(
            definition["pattern"],
            label,
            re.IGNORECASE,
        ):
            return definition

    return None


def normalize_numeric_text(value):
    """
    Normalize formatting artifacts in extracted numeric text.

    Examples:
        '1 ,420'  -> '1,420'
        '1 ,1 50' -> '1,150'
        '1 9.0%'  -> '19.0%'
    """

    text = str(value).strip()

    # Remove spaces around thousands separators.
    text = re.sub(r"\s*,\s*", ",", text)

    # Join digits separated by extraction-added spaces.
    text = re.sub(r"(?<=\d)\s+(?=\d)", "", text)

    return text


def parse_numeric_value(value):
    """Parse a numeric value without guessing ambiguous text."""

    cleaned = normalize_numeric_text(value)

    cleaned = cleaned.replace(",", "").replace("%", "").strip()

    if not re.fullmatch(r"[+-]?\d+(?:\.\d+)?", cleaned):
        return None

    number = float(cleaned)

    return int(number) if number.is_integer() else number


def identify_unit(label: str):
    """Identify the measurement unit from a metric label."""

    if not isinstance(label, str):
        return None

    unit_patterns = {
        "tCO2e": r"\btco2e\b",
        "kWh": r"\bkwh\b",
        "MWh": r"\bmwh\b",
        "%": r"\%",
        "employees": r"\bemployees?\b",
    }

    for unit, pattern in unit_patterns.items():

        if re.search(pattern, label, re.IGNORECASE):
            return unit

    definition = identify_metric(label)

    return definition["unit"] if definition else None


# ============================================================
# EXCEL EVIDENCE EXTRACTION
# ============================================================

def extract_excel_evidence(file_path: str) -> dict:
    """
    Extract ESG metrics and values from Excel worksheets.

    Preserves reporting period, worksheet and row number.
    """

    path = Path(file_path)

    if not path.exists():
        raise FileNotFoundError(f"File not found: {file_path}")

    if path.suffix.lower() not in {".xlsx", ".xlsm"}:
        raise ValueError("Only .xlsx and .xlsm files are supported.")

    document = process_document(str(path))
    extraction_data = document["extraction_data"]

    evidence_records = []

    for sheet in extraction_data["sheets"]:

        rows = sheet["rows"]

        if not rows:
            continue

        headers = rows[0]["values"]

        for row in rows[1:]:

            values = row["values"]

            if not values:
                continue

            label = str(values[0]).strip()
            definition = identify_metric(label)

            if not definition:
                continue

            unit = identify_unit(label)

            for column_index, value in enumerate(values[1:], start=1):

                if column_index >= len(headers):
                    continue

                if value is None or str(value).strip() == "":
                    continue

                period = str(headers[column_index]).strip()

                numeric_value = parse_numeric_value(value)

                if numeric_value is None:
                    continue

                evidence_records.append({
                    "metric": definition["metric"],
                    "value": numeric_value,
                    "unit": unit,
                    "reporting_period": period,
                    "category": definition["category"],
                    "source": {
                        "filename": path.name,
                        "sheet": sheet["sheet_name"],
                        "row": row["row_number"],
                        "column": column_index + 1,
                    },
                    "status": "extracted",
                })

    return {
        "filename": path.name,
        "total_evidence_records": len(evidence_records),
        "evidence_records": evidence_records,
        "status": "success" if evidence_records else "no_evidence_found",
    }


# ============================================================
# PDF EVIDENCE EXTRACTION
# ============================================================


def extract_pdf_evidence(file_path: str) -> dict:
    """
    Extract ESG scorecard evidence from PDF text.

    Supports both inline OCR rows and multiline table layouts.
    Preserves page-level source references.
    """
    from extraction.pdf_extractor import extract_pdf

    path = Path(file_path)

    if not path.exists():
        raise FileNotFoundError(f"File not found: {file_path}")

    if path.suffix.lower() != ".pdf":
        raise ValueError("Only PDF files are supported.")

    document = extract_pdf(str(path))

    supported_metrics = {
        "Scope 1 & 2 GHG Emissions",
        "Renewable Energy Share",
        "Employee Retention Rate",
        "Women in Leadership & Technical Roles",
        "Independent Board Representation",
    }

    definitions = [
        definition for definition in METRIC_DEFINITIONS
        if definition["metric"] in supported_metrics
    ]

    evidence_records = []

    for page in document.get("pages", []):
        page_number = page["page_number"]
        lines = [
            line.strip()
            for line in page.get("text", "").splitlines()
            if line.strip()
        ]

        header_index = next(
            (
                i for i, line in enumerate(lines)
                if re.search(
                    r"ESG\s+Pillar\s*&\s*Metric",
                    line,
                    re.IGNORECASE,
                )
            ),
            None,
        )

        if header_index is None:
            continue

        table_lines = lines[header_index + 1:]

        for index, line in enumerate(table_lines):
            for definition in definitions:
                match = re.search(
                    definition["pattern"],
                    line,
                    re.IGNORECASE,
                )

                if not match:
                    continue

                # First try to extract values from the same OCR line.
                remaining = line[match.end():]
                numbers = re.findall(
                    r"(?<![\w.])[+-]?\d[\d,]*(?:\.\d+)?%?",
                    remaining,
                )

                # If values are on subsequent lines, collect them.
                if len(numbers) < 2:
                    numbers = []
                    for following_line in table_lines[index + 1:index + 4]:
                        numbers.extend(
                            re.findall(
                                r"(?<![\w.])[+-]?\d[\d,]*(?:\.\d+)?%?",
                                following_line,
                            )
                        )
                        if len(numbers) >= 2:
                            break

                if len(numbers) < 2:
                    continue

                fy_2024_value = parse_numeric_value(numbers[0])
                fy_2025_value = parse_numeric_value(numbers[1])

                if fy_2024_value is None or fy_2025_value is None:
                    continue

                for period, value, original_value in [
                    ("FY 2024", fy_2024_value, numbers[0]),
                    ("FY 2025", fy_2025_value, numbers[1]),
                ]:
                    evidence_records.append({
                        "metric": definition["metric"],
                        "value": value,
                        "unit": definition["unit"],
                        "reporting_period": period,
                        "category": definition["category"],
                        "source": {
                            "filename": path.name,
                            "page": page_number,
                            "metric_text": line,
                            "value_text": original_value,
                            "table": (
                                "2025 Sustainability & Governance Scorecard"
                            ),
                        },
                        "status": "extracted",
                    })

                break

    return {
        "filename": path.name,
        "total_evidence_records": len(evidence_records),
        "evidence_records": evidence_records,
        "status": "success" if evidence_records else "no_evidence_found",
    }



# ============================================================
# DOCX EVIDENCE EXTRACTION
# ============================================================

def extract_docx_evidence(file_path: str) -> dict:
    """
    Extract ESG metrics and numerical values from DOCX tables.

    Preserves table number, row number and column number.

    Supports the inspected sample DOCX scorecard structure.
    """

    path = Path(file_path)

    if not path.exists():
        raise FileNotFoundError(f"File not found: {file_path}")

    if path.suffix.lower() != ".docx":
        raise ValueError("Only DOCX files are supported.")

    document = process_document(str(path))
    extraction_data = document["extraction_data"]

    evidence_records = []

    for table in extraction_data["tables"]:

        table_number = table["table_number"]
        rows = table["rows"]

        if not rows:
            continue

        # Identify the scorecard header.
        header_text = " ".join(
            str(cell)
            for cell in rows[0]
        )

        if not re.search(
            r"ESG\s+Pillar\s*&\s*Metric",
            header_text,
            re.IGNORECASE,
        ):
            continue

        # Confirm that the table has both reporting periods.
        if not (
            re.search(r"FY\s*2024", header_text, re.IGNORECASE)
            and re.search(r"FY\s*2025", header_text, re.IGNORECASE)
        ):
            continue

        for row_index, row in enumerate(rows[1:], start=2):

            if len(row) < 3:
                continue

            metric_label = str(row[0]).strip()
            definition = identify_metric(metric_label)

            if not definition:
                continue

            # First value column = FY 2024.
            # Second value column = FY 2025.
            period_columns = [
                ("FY 2024", 2),
                ("FY 2025", 3),
            ]

            for period, column_number in period_columns:

                if column_number > len(row):
                    continue

                original_value = row[column_number - 1]

                numeric_value = parse_numeric_value(original_value)

                if numeric_value is None:
                    continue

                evidence_records.append({
                    "metric": definition["metric"],
                    "value": numeric_value,
                    "unit": definition["unit"],
                    "reporting_period": period,
                    "category": definition["category"],
                    "source": {
                        "filename": path.name,
                        "table": table_number,
                        "row": row_index,
                        "column": column_number,
                        "metric_text": metric_label,
                        "value_text": str(original_value),
                    },
                    "status": "extracted",
                })

    return {
        "filename": path.name,
        "total_evidence_records": len(evidence_records),
        "evidence_records": evidence_records,
        "status": "success" if evidence_records else "no_evidence_found",
    }
