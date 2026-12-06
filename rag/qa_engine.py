
import re
import requests

from rag.retriever import retrieve_evidence


OLLAMA_BASE_URL = "http://localhost:11434"
LLM_MODEL = "llama3.2:3b"

COLLECTION_NAME = "esg_documents_lineage"


# ---------------------------------------------------------
# 1. Identify requested metrics and reporting year
# ---------------------------------------------------------

METRIC_ALIASES = {
    "electricity_consumption": [
        "electricity consumption",
        "electricity usage",
        "power consumption",
    ],
    "women_employees": [
        "women employees",
        "female employees",
        "number of women employees",
    ],
    "total_employees": [
        "total employees",
        "number of employees",
        "employee count",
        "workforce",
    ],
    "renewable_energy": [
        "renewable energy",
        "renewable energy share",
        "renewable electricity",
    ],
    "scope_1": [
        "scope 1 emissions",
        "scope 1 ghg",
        "scope 1",
    ],
    "scope_2": [
        "scope 2 emissions",
        "scope 2 ghg",
        "scope 2",
    ],
}


def identify_requested_metrics(question: str) -> list:

    question_lower = question.lower()
    requested = []

    asks_both_scopes = (
        "scope 1" in question_lower
        and "scope 2" in question_lower
    )

    if asks_both_scopes:
        requested.extend(["scope_1", "scope_2"])

    for metric_key, aliases in METRIC_ALIASES.items():

        if metric_key in requested:
            continue

        if metric_key in ["scope_1", "scope_2"] and asks_both_scopes:
            continue

        if any(alias in question_lower for alias in aliases):
            requested.append(metric_key)

    return requested


def identify_requested_year(question: str):

    match = re.search(
        r"\bFY\s*(20\d{2})\b",
        question,
        re.IGNORECASE,
    )

    if match:
        return match.group(1)

    return None


# ---------------------------------------------------------
# 2. Common evidence and source-location helpers
# ---------------------------------------------------------

def normalize_label(label: str) -> str:

    label = label.lower()
    label = re.sub(r"\([^)]*\)", "", label)
    label = re.sub(r"[^a-z0-9]+", " ", label)

    return " ".join(label.split())


def get_chunk_text(item: dict) -> str:

    return item.get("text", item.get("document", ""))


def get_chunk_metadata(item: dict) -> dict:

    metadata = item.get("metadata", {})

    if not isinstance(metadata, dict):
        return {}

    return metadata


def format_source_reference(item: dict) -> str:
    """
    Build a human-readable source reference from chunk metadata.
    """

    metadata = get_chunk_metadata(item)

    filename = metadata.get("filename", "Unknown source")

    # PDF page reference.
    if metadata.get("page_number") is not None:

        location = f'Page {metadata["page_number"]}'

    # DOCX table row reference.
    elif (
        metadata.get("table_number") is not None
        and metadata.get("row_number") is not None
    ):

        location = (
            f'Table {metadata["table_number"]}, '
            f'Row {metadata["row_number"]}'
        )

    # DOCX paragraph reference.
    elif metadata.get("paragraph_number") is not None:

        location = (
            f'Paragraph {metadata["paragraph_number"]}'
        )

    # Excel worksheet row reference.
    elif (
        metadata.get("sheet_name") is not None
        and metadata.get("row_number") is not None
    ):

        location = (
            f'Sheet {metadata["sheet_name"]}, '
            f'Row {metadata["row_number"]}'
        )

    else:

        location = metadata.get(
            "source_location",
            "Location unavailable",
        )

    return f"{filename} — {location}"


def get_source_references(evidence: list) -> list:
    """
    Return unique source references from retrieved evidence.
    """

    references = []

    for item in evidence:

        reference = format_source_reference(item)

        if reference not in references:
            references.append(reference)

    return references


def format_sources_section(references: list) -> str:

    if not references:
        return "**Sources:**\n- No source locations available."

    return (
        "**Sources:**\n"
        + "\n".join(f"- {reference}" for reference in references)
    )


# ---------------------------------------------------------
# 3. Parse tabular evidence
# ---------------------------------------------------------

def parse_tabular_evidence(retrieved_evidence: list) -> list:
    """
    Parse Excel-style rows from retrieved chunks.

    Expected format:

    Sheet: Sheet1 | Row 1: ESG Metric | FY 2024 | FY 2025
    Sheet: Sheet1 | Row 2: Electricity Consumption (kWh) | 140000 | 125000
    """

    parsed_records = []

    for item in retrieved_evidence:

        chunk_text = get_chunk_text(item)
        metadata = get_chunk_metadata(item)

        filename = metadata.get("filename", "Unknown source")

        header_years = None

        for line in chunk_text.splitlines():

            line = line.strip()

            if not line:
                continue

            row_match = re.search(
                r"(?:Sheet:\s*(.*?)\s*\|\s*)?Row\s+(\d+):\s*(.*)",
                line,
                re.IGNORECASE,
            )

            if not row_match:
                continue

            sheet_name = (
                row_match.group(1)
                or metadata.get("sheet_name", "Unknown sheet")
            )

            row_number = int(row_match.group(2))
            row_content = row_match.group(3)

            columns = [
                column.strip()
                for column in row_content.split("|")
            ]

            if len(columns) < 2:
                continue

            # Identify the financial-year header.
            if any(
                re.search(
                    r"\bFY\s*20\d{2}\b",
                    column,
                    re.IGNORECASE,
                )
                for column in columns
            ):

                header_years = {}

                for index, column in enumerate(columns):

                    year_match = re.search(
                        r"\bFY\s*(20\d{2})\b",
                        column,
                        re.IGNORECASE,
                    )

                    if year_match:
                        header_years[year_match.group(1)] = index

                continue

            if not header_years:
                continue

            metric_label = columns[0]

            for year, column_index in header_years.items():

                if column_index >= len(columns):
                    continue

                raw_value = columns[column_index]

                numeric_match = re.search(
                    r"-?\d[\d,]*(?:\.\d+)?",
                    raw_value,
                )

                if not numeric_match:
                    continue

                numeric_value = (
                    numeric_match.group(0).replace(",", "")
                )

                parsed_records.append({
                    "metric_label": metric_label,
                    "normalized_label": normalize_label(metric_label),
                    "year": year,
                    "value": numeric_value,
                    "unit": identify_unit(metric_label),
                    "filename": filename,
                    "sheet": sheet_name,
                    "row": row_number,
                    "source_reference": (
                        f"{filename} — "
                        f"Sheet {sheet_name}, Row {row_number}"
                    ),
                })

    return parsed_records


def identify_unit(metric_label: str) -> str:

    label = metric_label.lower()

    if "tco2e" in label:
        return "tCO2e"

    if "kwh" in label:
        return "kWh"

    if "%" in label or "percent" in label or "share" in label:
        return "%"

    if "employee" in label or "workforce" in label:
        return "employees"

    return "unit not specified"


# ---------------------------------------------------------
# 4. Match requested metrics
# ---------------------------------------------------------

def metric_matches(metric_key: str, label: str) -> bool:

    normalized = normalize_label(label)

    expected_labels = {
        "electricity_consumption": [
            "electricity consumption",
        ],
        "women_employees": [
            "women employees",
        ],
        "total_employees": [
            "total employees",
        ],
        "renewable_energy": [
            "renewable energy",
        ],
        "scope_1": [
            "scope 1 emissions",
        ],
        "scope_2": [
            "scope 2 emissions",
        ],
    }

    return normalized in expected_labels.get(metric_key, [])


# ---------------------------------------------------------
# 5. Deterministic numerical answer generation
# ---------------------------------------------------------

def get_deterministic_answer(
    question: str,
    retrieved_evidence: list,
):

    requested_metrics = identify_requested_metrics(question)
    requested_year = identify_requested_year(question)

    if not requested_metrics or not requested_year:
        return None

    records = parse_tabular_evidence(retrieved_evidence)

    if not records:
        return None

    matched_records = []

    for metric_key in requested_metrics:

        matches = [
            record
            for record in records
            if record["year"] == requested_year
            and metric_matches(
                metric_key,
                record["metric_label"],
            )
        ]

        if not matches:
            return None

        matched_records.extend(matches)

    answer_lines = []
    source_lines = []

    for metric_key in requested_metrics:

        metric_records = [
            record
            for record in matched_records
            if metric_matches(
                metric_key,
                record["metric_label"],
            )
        ]

        distinct_values = {
            record["value"]
            for record in metric_records
        }

        # Do not silently select between conflicting values.
        if len(distinct_values) > 1:

            conflict_sources = [
                (
                    f'{record["source_reference"]}: '
                    f'{record["value"]}'
                )
                for record in metric_records
            ]

            return (
                "I found conflicting values for "
                f"{metric_key.replace('_', ' ')} in FY{requested_year}.\n"
                "I cannot provide a single verified value.\n\n"
                "**Sources checked:**\n"
                + "\n".join(
                    f"- {source}"
                    for source in conflict_sources
                )
            )

        selected = metric_records[0]

        display_name = selected["metric_label"]

        answer_lines.append(
            f'- **{display_name} (FY{requested_year}):** '
            f'{selected["value"]} {selected["unit"]}'
        )

        for record in metric_records:

            source_reference = record["source_reference"]

            if source_reference not in source_lines:
                source_lines.append(source_reference)

    answer = (
        f"Based on the retrieved tabular evidence for FY{requested_year}:\n\n"
        + "\n".join(answer_lines)
        + "\n\n"
        + format_sources_section(source_lines)
        + "\n\nThese values are extracted directly from the source table. "
          "They have not been independently audited."
    )

    return answer


# ---------------------------------------------------------
# 6. LLM fallback for narrative questions
# ---------------------------------------------------------

def build_prompt(question: str, evidence: list) -> str:

    context_parts = []

    for index, item in enumerate(evidence, start=1):

        metadata = get_chunk_metadata(item)

        filename = metadata.get("filename", "Unknown source")
        location = format_source_reference(item)
        chunk_text = get_chunk_text(item)

        context_parts.append(
            f"Evidence {index}\n"
            f"Source: {filename}\n"
            f"Exact location: {location}\n"
            f"Content:\n{chunk_text}"
        )

    context = "\n\n".join(context_parts)

    return f"""
You are an ESG reporting assistant.

Answer the user's question using ONLY the supplied evidence.

Rules:
1. Never invent values, facts, dates, or disclosures.
2. If the evidence does not contain the requested information,
   clearly state that the information was not found.
3. Missing disclosure does NOT automatically mean non-compliance.
4. Do not combine Scope 1, Scope 2, and Scope 3 values unless
   the evidence explicitly supports that calculation.
5. Do not combine values from different reporting boundaries.
6. If sources provide different values, disclose the difference.
7. Clearly distinguish reported facts from your interpretation.
8. Do not invent page numbers, table numbers, row numbers,
   or source locations.
9. A separate source list will be added by the application.
   Do not generate your own source list.
10. Keep the answer clear and professional.

Evidence:
{context}

User question:
{question}

Answer:
"""


def generate_answer(question: str, evidence: list) -> str:

    prompt = build_prompt(question, evidence)

    try:

        response = requests.post(
            f"{OLLAMA_BASE_URL}/api/chat",
            json={
                "model": LLM_MODEL,
                "messages": [
                    {
                        "role": "user",
                        "content": prompt,
                    }
                ],
                "stream": False,
                "options": {
                    "temperature": 0.1,
                },
            },
            timeout=180,
        )

        response.raise_for_status()

        result = response.json()

        answer = (
            result.get("message", {})
            .get("content", "")
            .strip()
        )

        if not answer:
            raise RuntimeError(
                "Ollama returned an empty answer."
            )

        return answer

    except requests.RequestException as error:

        raise RuntimeError(
            f"Could not generate an answer using Ollama: {error}"
        ) from error


# ---------------------------------------------------------
# 7. Main QA function
# ---------------------------------------------------------

def answer_question(
    question: str,
    top_k: int = 5,
    collection_name: str = COLLECTION_NAME,
) -> dict:

    retrieved_evidence = retrieve_evidence(
        question,
        top_k=top_k,
        collection_name=collection_name,
    )

    if not retrieved_evidence:

        return {
            "question": question,
            "answer": (
                "I could not find relevant evidence in the indexed documents."
            ),
            "sources": [],
            "retrieved_evidence": [],
            "status": "no_evidence",
            "answer_method": "none",
        }

    # Build exact references from retrieved metadata.
    source_references = get_source_references(
        retrieved_evidence
    )

    source_filenames = list(dict.fromkeys(
        get_chunk_metadata(item).get(
            "filename", "Unknown source"
        )
        for item in retrieved_evidence
    ))

    # First attempt: deterministic tabular answer.
    deterministic_answer = get_deterministic_answer(
        question,
        retrieved_evidence,
    )

    if deterministic_answer is not None:

        return {
            "question": question,
            "answer": deterministic_answer,
            "sources": source_filenames,
            "source_references": source_references,
            "retrieved_evidence": retrieved_evidence,
            "status": "success",
            "answer_method": "deterministic_tabular_extraction",
        }

    # Fallback: local LLM for narrative questions.
    answer = generate_answer(
        question,
        retrieved_evidence,
    )

    # Add source references outside the LLM response.
    answer += (
        "\n\n"
        + format_sources_section(source_references)
    )

    return {
        "question": question,
        "answer": answer,
        "sources": source_filenames,
        "source_references": source_references,
        "retrieved_evidence": retrieved_evidence,
        "status": "success",
        "answer_method": "llm_fallback",
    }
