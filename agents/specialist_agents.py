from compliance.compliance_checker import evaluate_disclosures

from agents.report_generator import (
    build_esg_report,
    save_esg_report,
)

import math
from datetime import datetime, timezone
from pathlib import Path

from extraction.document_processor import process_document

from agents.esg_mapper import classify_document
from agents.evidence_extractor import (
    extract_excel_evidence,
    extract_pdf_evidence,
    extract_docx_evidence,
)
from agents.conflict_detector import detect_conflicts

from calculations.esg_calculator import run_esg_calculations

from rag.retriever import index_document, COLLECTION_NAME
from rag.qa_engine import answer_question


def make_trace(agent: str, event: str, message: str) -> dict:
    """Create a consistent workflow trace entry."""

    return {
        "agent": agent,
        "event": event,
        "message": message,
        "timestamp": datetime.now(timezone.utc).isoformat(),
    }


def update_task_status(
    plan: list,
    agent_name: str,
    status: str
) -> list:
    """Update the status of a task in the execution plan."""

    updated_plan = []

    for task in plan:
        updated_task = task.copy()

        if updated_task.get("agent") == agent_name:
            updated_task["status"] = status

        updated_plan.append(updated_task)

    return updated_plan


def document_extraction_node(state: dict) -> dict:
    """
    Extract text and structured content from all supplied documents.
    """

    extracted_documents = []
    errors = list(state.get("errors", []))

    for file_path in state.get("document_paths", []):
        path = Path(file_path)

        try:
            document = process_document(str(path))

            if document.get("status") != "success":
                errors.append(
                    f"Extraction failed for {path.name}"
                )
                continue

            extracted_documents.append({
                "filename": path.name,
                "file_path": str(path),
                "file_type": document.get("file_type"),
                "normalized_text": document.get(
                    "normalized_text", ""
                ),
                "extraction_data": document.get(
                    "extraction_data", {}
                ),
                "status": "success",
            })

        except Exception as error:
            errors.append(
                f"Document extraction error for "
                f"{path.name}: {error}"
            )

    success = bool(extracted_documents)

    trace = list(state.get("workflow_trace", []))
    trace.append(
        make_trace(
            "Document Extraction",
            "completed" if success else "failed",
            (
                f"Successfully processed "
                f"{len(extracted_documents)} document(s)."
                if success
                else "No documents could be processed."
            ),
        )
    )

    return {
        "extracted_documents": extracted_documents,
        "errors": errors,
        "plan": update_task_status(
            state.get("plan", []),
            "Document Extraction",
            "completed" if success else "failed",
        ),
        "workflow_trace": trace,
        "status": "documents_extracted" if success else "failed",
    }


def esg_mapping_node(state: dict) -> dict:
    """
    Classify the extracted document text into ESG categories.
    """

    classification_results = {}
    errors = list(state.get("errors", []))

    for document in state.get("extracted_documents", []):
        filename = document["filename"]
        text = document.get("normalized_text", "")

        try:
            result = classify_document(text)
            classification_results[filename] = result

        except Exception as error:
            errors.append(
                f"ESG mapping error for {filename}: {error}"
            )

    success = bool(classification_results)

    trace = list(state.get("workflow_trace", []))
    trace.append(
        make_trace(
            "ESG Mapping",
            "completed" if success else "failed",
            (
                f"Classified {len(classification_results)} "
                "document(s) into ESG categories."
                if success
                else "No documents could be classified."
            ),
        )
    )

    return {
        "esg_classification": classification_results,
        "errors": errors,
        "plan": update_task_status(
            state.get("plan", []),
            "ESG Mapping",
            "completed" if success else "failed",
        ),
        "workflow_trace": trace,
        "status": "esg_mapped" if success else "failed",
    }


def evidence_extraction_node(state: dict) -> dict:
    """
    Extract numerical ESG evidence using the existing
    PDF, DOCX and Excel evidence extractors.
    """

    all_evidence_records = []
    extraction_results = []
    errors = list(state.get("errors", []))

    extractor_map = {
        ".pdf": extract_pdf_evidence,
        ".docx": extract_docx_evidence,
        ".xlsx": extract_excel_evidence,
        ".xlsm": extract_excel_evidence,
    }

    for document in state.get("extracted_documents", []):
        file_path = document["file_path"]
        path = Path(file_path)

        extractor = extractor_map.get(path.suffix.lower())

        if extractor is None:
            errors.append(
                f"No evidence extractor available for {path.name}"
            )
            continue

        try:
            result = extractor(file_path)

            records = result.get("evidence_records", [])

            all_evidence_records.extend(records)

            extraction_results.append({
                "filename": path.name,
                "total_evidence_records": len(records),
                "status": result.get("status"),
            })

        except Exception as error:
            errors.append(
                f"Evidence extraction error for "
                f"{path.name}: {error}"
            )

    success = bool(all_evidence_records)

    trace = list(state.get("workflow_trace", []))
    trace.append(
        make_trace(
            "Evidence Extraction",
            "completed" if success else "no_evidence",
            (
                f"Extracted {len(all_evidence_records)} "
                "ESG evidence record(s)."
                if success
                else "No numerical ESG evidence was extracted."
            ),
        )
    )

    return {
        "evidence_records": all_evidence_records,
        "extraction_results": extraction_results,
        "errors": errors,
        "plan": update_task_status(
            state.get("plan", []),
            "Evidence Extraction",
            "completed" if success else "failed",
        ),
        "workflow_trace": trace,
        "status": "evidence_extracted" if success else "failed",
    }


def conflict_detection_node(state: dict) -> dict:
    """
    Detect conflicts and corroboration across extracted evidence.
    """

    evidence_records = state.get("evidence_records", [])

    try:
        result = detect_conflicts(evidence_records)

        trace = list(state.get("workflow_trace", []))
        trace.append(
            make_trace(
                "Conflict Detection",
                "completed",
                (
                    f"Compared {result['summary']['total_comparisons']} "
                    "evidence groups. "
                    f"Found {result['summary']['conflicts']} conflict(s) "
                    "and "
                    f"{result['summary']['requires_review']} "
                    "item(s) requiring review."
                ),
            )
        )

        return {
            "conflict_results": result,
            "plan": update_task_status(
                state.get("plan", []),
                "Conflict Detection",
                "completed",
            ),
            "workflow_trace": trace,
            "status": "conflicts_checked",
        }

    except Exception as error:
        errors = list(state.get("errors", []))
        errors.append(f"Conflict detection error: {error}")

        trace = list(state.get("workflow_trace", []))
        trace.append(
            make_trace(
                "Conflict Detection",
                "failed",
                str(error),
            )
        )

        return {
            "errors": errors,
            "plan": update_task_status(
                state.get("plan", []),
                "Conflict Detection",
                "failed",
            ),
            "workflow_trace": trace,
            "status": "failed",
        }
    
def calculation_node(state: dict) -> dict:
    """
    Run deterministic ESG calculations using extracted evidence.
    """

    evidence_records = state.get("evidence_records", [])
    trace = list(state.get("workflow_trace", []))
    errors = list(state.get("errors", []))

    try:
        result = run_esg_calculations(
            evidence_records,
            previous_period="FY 2024",
            current_period="FY 2025",
        )

        trace.append(
            make_trace(
                "Calculation",
                "completed",
                (
                    f"Completed {result['summary']['successful']} "
                    f"of {result['summary']['total_calculations']} "
                    "ESG calculations."
                ),
            )
        )

        return {
            "calculation_results": result,
            "plan": update_task_status(
                state.get("plan", []),
                "Calculation",
                "completed",
            ),
            "workflow_trace": trace,
            "status": "calculations_completed",
        }

    except Exception as error:
        errors.append(f"Calculation error: {error}")

        trace.append(
            make_trace("Calculation", "failed", str(error))
        )

        return {
            "errors": errors,
            "plan": update_task_status(
                state.get("plan", []),
                "Calculation",
                "failed",
            ),
            "workflow_trace": trace,
            "status": "failed",
        }


def rag_node(state: dict) -> dict:
    """
    Index documents and answer the user's question
    using the existing evidence-aware RAG system.
    """

    trace = list(state.get("workflow_trace", []))
    errors = list(state.get("errors", []))

    index_results = []
    successful_indexes = 0

    # Index each supplied document into the lineage collection.
    for document in state.get("extracted_documents", []):
        file_path = document["file_path"]

        try:
            result = index_document(
                file_path,
                collection_name=COLLECTION_NAME,
            )

            index_results.append(result)

            if result.get("status") == "success":
                successful_indexes += 1
            else:
                errors.append(
                    f"RAG indexing issue for "
                    f"{document['filename']}: "
                    f"{result.get('status')}"
                )

        except Exception as error:
            errors.append(
                f"RAG indexing error for "
                f"{document['filename']}: {error}"
            )

    rag_answer = None
    question = state.get("question", "").strip()

    # Run question answering only when a question is supplied
    # and at least one document was indexed successfully.
    if question and successful_indexes > 0:
        try:
            rag_answer = answer_question(
                question,
                collection_name=COLLECTION_NAME,
            )

        except Exception as error:
            errors.append(f"RAG question-answering error: {error}")

    success = successful_indexes > 0

    trace.append(
        make_trace(
            "RAG",
            "completed" if success else "failed",
            (
                f"Indexed {successful_indexes} of "
                f"{len(index_results)} document(s) into "
                f"{COLLECTION_NAME}."
                if success
                else "No documents were indexed successfully."
            ),
        )
    )

    


    return {
        "rag_index_results": index_results,
        "rag_results": [rag_answer] if rag_answer else [],
        "errors": errors,
        "plan": update_task_status(
            state.get("plan", []),
            "RAG",
            "completed" if success else "failed",
        ),
        "workflow_trace": trace,
        "status": "rag_completed" if success else "failed",
    }


def is_valid_number(value):
    """Return True only for finite numeric values, excluding booleans."""

    return (
        isinstance(value, (int, float))
        and not isinstance(value, bool)
        and math.isfinite(value)
    )


def values_match(actual, expected, tolerance=0.01):
    """Compare numeric values with a small rounding tolerance."""

    return (
        is_valid_number(actual)
        and is_valid_number(expected)
        and math.isclose(
            float(actual),
            float(expected),
            rel_tol=1e-9,
            abs_tol=tolerance,
        )
    )


def verify_evidence_records(evidence_records):
    """Validate evidence values and their source locations."""

    passed = []
    warnings = []
    failed_checks = []

    if not isinstance(evidence_records, list) or not evidence_records:
        failed_checks.append("No valid ESG evidence record list was supplied.")
        return passed, warnings, failed_checks

    for index, record in enumerate(evidence_records, start=1):
        if not isinstance(record, dict):
            failed_checks.append(
                f"Evidence record {index} is not a valid dictionary."
            )
            continue

        metric = record.get("metric", f"Record {index}")
        source = record.get("source")
        problems = []

        if not record.get("metric"):
            problems.append("missing metric name")

        if not record.get("reporting_period"):
            problems.append("missing reporting period")

        if not record.get("unit"):
            problems.append("missing unit")

        if not is_valid_number(record.get("value")):
            problems.append("invalid or non-finite numeric value")

        if not isinstance(source, dict):
            problems.append("missing source information")
        else:
            if not source.get("filename"):
                problems.append("missing source filename")

            location_fields = (
                "sheet",
                "page",
                "table",
                "row",
                "paragraph",
            )

            if not any(source.get(field) is not None for field in location_fields):
                problems.append("missing source location")

        if record.get("status") != "extracted":
            problems.append("record status is not extracted")

        if problems:
            failed_checks.append(
                f"{metric} (record {index}): " + ", ".join(problems)
            )
        else:
            passed.append(
                f"{metric} ({record['reporting_period']}) has a valid "
                "numeric value and source location."
            )

    return passed, warnings, failed_checks


def verify_calculation(calculation):
    """Independently recalculate a supported ESG calculation."""

    metric = calculation.get("metric", "Unknown calculation")
    value = calculation.get("value")
    inputs = calculation.get("inputs", {})

    if calculation.get("status") != "calculated":
        return None, (
            f"{metric}: calculation status is "
            f"{calculation.get('status', 'missing')}."
        )

    if not is_valid_number(value):
        return False, f"{metric}: calculated value is invalid."

    expected = None

    if metric == "Total Scope 1 & 2 GHG Emissions":
        scope1 = inputs.get("scope_1", {})
        scope2 = inputs.get("scope_2", {})

        if (
            scope1.get("status") != "success"
            or scope2.get("status") != "success"
            or not is_valid_number(scope1.get("value"))
            or not is_valid_number(scope2.get("value"))
            or not scope1.get("sources")
            or not scope2.get("sources")
        ):
            return False, f"{metric}: input evidence is incomplete."

        expected = round(
            scope1["value"] + scope2["value"], 2
        )

    elif metric == "Total Scope 1 & 2 GHG Emissions YoY Change":
        previous = inputs.get("previous_total", {})
        current = inputs.get("current_total", {})

        if (
            previous.get("status") != "calculated"
            or current.get("status") != "calculated"
            or not is_valid_number(previous.get("value"))
            or not is_valid_number(current.get("value"))
        ):
            return False, f"{metric}: previous or current total is invalid."

        if previous["value"] == 0:
            return False, f"{metric}: zero baseline makes the result undefined."

        expected = round(
            (
                (current["value"] - previous["value"])
                / abs(previous["value"])
            ) * 100,
            2,
        )

    elif metric == "Electricity Consumption":
        previous = inputs.get("previous", {})
        current = inputs.get("current", {})

        if (
            previous.get("status") != "success"
            or current.get("status") != "success"
            or not is_valid_number(previous.get("value"))
            or not is_valid_number(current.get("value"))
            or not previous.get("sources")
            or not current.get("sources")
        ):
            return False, f"{metric}: input evidence is incomplete."

        if previous["value"] == 0:
            return False, f"{metric}: zero baseline makes the result undefined."

        expected = round(
            (
                (current["value"] - previous["value"])
                / abs(previous["value"])
            ) * 100,
            2,
        )

    elif metric == "Women Employee Representation":
        women = inputs.get("women_employees", {})
        total = inputs.get("total_employees", {})

        if (
            women.get("status") != "success"
            or total.get("status") != "success"
            or not is_valid_number(women.get("value"))
            or not is_valid_number(total.get("value"))
            or not women.get("sources")
            or not total.get("sources")
        ):
            return False, f"{metric}: input evidence is incomplete."

        if total["value"] <= 0 or women["value"] < 0:
            return False, f"{metric}: invalid workforce input values."

        if women["value"] > total["value"]:
            return False, f"{metric}: women employees exceed total employees."

        expected = round(
            (women["value"] / total["value"]) * 100,
            2,
        )

    else:
        return None, f"{metric}: no independent verification rule is configured."

    if not values_match(value, expected):
        return False, (
            f"{metric}: stored result {value} does not match "
            f"independently recalculated result {expected}."
        )

    return True, f"{metric}: calculation independently verified."


def verify_calculations(calculation_results):
    """Validate all calculations produced by the ESG calculation engine."""

    passed = []
    warnings = []
    failed_checks = []

    if not isinstance(calculation_results, dict):
        failed_checks.append("Calculation results are not a valid dictionary.")
        return passed, warnings, failed_checks

    calculations = calculation_results.get("calculations", [])

    if not isinstance(calculations, list) or not calculations:
        failed_checks.append("No calculation results were supplied.")
        return passed, warnings, failed_checks

    for calculation in calculations:
        if not isinstance(calculation, dict):
            failed_checks.append("A calculation result is not a valid dictionary.")
            continue

        result, message = verify_calculation(calculation)

        if result is True:
            passed.append(message)
        elif result is False:
            failed_checks.append(message)
        else:
            warnings.append(message)

    summary = calculation_results.get("summary", {})
    if not isinstance(summary, dict):
        failed_checks.append("Calculation summary is not a valid dictionary.")
        return passed, warnings, failed_checks

    actual_total = len(calculations)
    actual_successful = sum(
        item.get("status") == "calculated"
        for item in calculations
        if isinstance(item, dict)
    )

    if summary.get("total_calculations") != actual_total:
        failed_checks.append(
            "Calculation summary total does not match the actual results."
        )

    if summary.get("successful") != actual_successful:
        failed_checks.append(
            "Calculation summary successful count does not match the actual results."
        )

    return passed, warnings, failed_checks


def verify_conflict_results(conflict_results):
    """Check that conflict and review information is preserved."""

    passed = []
    warnings = []
    failed_checks = []

    if not conflict_results:
        warnings.append("Conflict detection results are unavailable.")
        return passed, warnings, failed_checks

    comparisons = conflict_results.get("comparisons", [])
    summary = conflict_results.get("summary", {})

    if not isinstance(comparisons, list) or not isinstance(summary, dict):
        failed_checks.append("Conflict detection results have an invalid structure.")
        return passed, warnings, failed_checks

    if any(not isinstance(item, dict) for item in comparisons):
        failed_checks.append("Conflict comparison list contains an invalid record.")
        return passed, warnings, failed_checks

    actual_conflicts = sum(
        item.get("status") == "conflict"
        for item in comparisons
    )

    actual_reviews = sum(
        bool(item.get("requires_review"))
        for item in comparisons
    )

    if summary.get("conflicts") != actual_conflicts:
        failed_checks.append(
            "Conflict summary does not match the comparison records."
        )
    else:
        passed.append(
            f"Conflict records are consistent: {actual_conflicts} confirmed conflict(s)."
        )

    if summary.get("requires_review") != actual_reviews:
        failed_checks.append(
            "Review summary does not match the comparison records."
        )
    elif actual_reviews:
        warnings.append(
            f"{actual_reviews} comparison(s) require further review."
        )
    else:
        passed.append("No comparison items require further review.")

    return passed, warnings, failed_checks


def verify_rag_results(rag_index_results, rag_results, question):
    """Check RAG indexing and answer traceability."""

    passed = []
    warnings = []
    failed_checks = []

    if not isinstance(rag_index_results, list):
        rag_index_results = []
        warnings.append("RAG indexing results have an invalid structure.")

    successful_indexes = [
        item
        for item in rag_index_results
        if isinstance(item, dict)
        and item.get("status") == "success"
        and isinstance(item.get("indexed_count"), (int, float))
        and item.get("indexed_count", 0) > 0
    ]

    if not isinstance(rag_results, list):
        rag_results = []
        warnings.append("RAG answer results have an invalid structure.")

    if not successful_indexes:
        failed_checks.append("No documents were indexed successfully.")
    else:
        passed.append(
            f"{len(successful_indexes)} document(s) were indexed successfully."
        )

    if question:
        if not rag_results:
            warnings.append(
                "A question was supplied, but no RAG answer was produced."
            )
        else:
            answer = rag_results[0]

            if not isinstance(answer, dict):
                warnings.append("RAG answer result is not a valid dictionary.")
                return passed, warnings, failed_checks

            if answer.get("status") != "success":
                warnings.append(
                    "The RAG answer did not report a successful status."
                )

            references = (
                answer.get("source_references")
                or answer.get("sources")
                or []
            )

            if answer.get("answer") and references:
                passed.append(
                    "RAG answer contains source reference information."
                )
            elif answer.get("answer"):
                warnings.append(
                    "RAG answer exists but has no source references."
                )
            else:
                warnings.append("RAG answer is empty.")

    return passed, warnings, failed_checks


def verification_node(state: dict) -> dict:
    """
    Verify evidence, calculations, conflicts and RAG traceability.
    """

    trace = list(state.get("workflow_trace", []))

    passed = []
    warnings = []
    failed_checks = []

    # 1. Evidence verification
    evidence_passed, evidence_warnings, evidence_failed = (
        verify_evidence_records(
            state.get("evidence_records", [])
        )
    )

    passed.extend(evidence_passed)
    warnings.extend(evidence_warnings)
    failed_checks.extend(evidence_failed)

    # 2. Calculation verification
    calculation_passed, calculation_warnings, calculation_failed = (
        verify_calculations(
            state.get("calculation_results", {})
        )
    )

    passed.extend(calculation_passed)
    warnings.extend(calculation_warnings)
    failed_checks.extend(calculation_failed)

    # 3. Conflict verification
    conflict_passed, conflict_warnings, conflict_failed = (
        verify_conflict_results(
            state.get("conflict_results", {})
        )
    )

    passed.extend(conflict_passed)
    warnings.extend(conflict_warnings)
    failed_checks.extend(conflict_failed)

    # 4. RAG verification
    rag_passed, rag_warnings, rag_failed = verify_rag_results(
        state.get("rag_index_results", []),
        state.get("rag_results", []),
        state.get("question", ""),
    )

    passed.extend(rag_passed)
    warnings.extend(rag_warnings)
    failed_checks.extend(rag_failed)

    # 5. Workflow and extraction warnings
    workflow_errors = state.get("errors", [])

    for error in workflow_errors:
        warnings.append(f"Workflow warning: {error}")

    for extraction in state.get("extraction_results", []):
        if not isinstance(extraction, dict):
            warnings.append("An extraction result has an invalid structure.")
            continue

        if extraction.get("total_evidence_records", 0) == 0:
            warnings.append(
                f"No structured ESG metrics were extracted from "
                f"{extraction.get('filename', 'an uploaded document')}. "
                "This does not establish non-compliance."
            )

    # Overall verification status
    if failed_checks:
        overall_status = "failed"
    elif warnings:
        overall_status = "passed_with_warnings"
    else:
        overall_status = "passed"

    verification_results = {
        "overall_status": overall_status,
        "passed": passed,
        "warnings": warnings,
        "failed_checks": failed_checks,
        "summary": {
            "total_passed": len(passed),
            "total_warnings": len(warnings),
            "total_failed": len(failed_checks),
        },
    }

    trace.append(
        make_trace(
            "Verification",
            overall_status,
            (
                f"Verification completed: {len(passed)} passed, "
                f"{len(warnings)} warning(s), "
                f"{len(failed_checks)} failed check(s)."
            ),
        )
    )

    # The verification stage has executed even if some checks failed.
    return {
        "verification_results": verification_results,
        "plan": update_task_status(
            state.get("plan", []),
            "Verification",
            "completed",
        ),
        "workflow_trace": trace,
        "status": "verification_completed",
    }


def report_generation_node(state):
    """Generate and save the final ESG analysis report."""

    trace = list(state.get("workflow_trace", []))
    errors = list(state.get("errors", []))

    try:
        # The workflow is entering its final stage.
        # Use the final status in the generated report.
        report_state = dict(state)
        report_state["status"] = "completed"

        report = build_esg_report(report_state)

        saved_files = save_esg_report(report)

        report_result = {
            "status": saved_files["status"],
            "report": report,
            "files": saved_files,
        }

        plan = update_task_status(
            state.get("plan", []),
            "Report Generation",
            "completed"
        )

        trace.append(
            make_trace(
                "Report Generation",
                "completed",
                "Generated JSON and Markdown ESG reports."
            )
        )

        return {
            "report": report,
            "report_generation_results": report_result,
            "plan": plan,
            "workflow_trace": trace,
            "status": "completed",
        }

    except Exception as exc:
        errors.append(f"Report Generation: {str(exc)}")

        trace.append(
            make_trace(
                "Report Generation",
                "failed",
                f"Report generation failed: {str(exc)}"
            )
        )

        return {
            "report_generation_results": {
                "status": "failed",
                "error": str(exc),
            },
            "errors": errors,
            "workflow_trace": trace,
            "status": "report_generation_failed",
        }




def compliance_node(state):
    """Evaluate ESG disclosure completeness."""

    trace = list(state.get("workflow_trace", []))
    errors = list(state.get("errors", []))

    try:
        evidence_records = state.get("evidence_records", [])
        conflict_results = state.get("conflict_results", {})

        compliance_results = evaluate_disclosures(
            evidence_records,
            conflict_results
        )

        plan = update_task_status(
            state.get("plan", []),
            "Compliance",
            "completed"
        )

        trace.append(
            make_trace(
                "Compliance",
                "completed",
                (
                    "Compliance assessment completed. "
                    f"{compliance_results['summary']['disclosed_metrics']} "
                    "metrics disclosed; "
                    f"{compliance_results['summary']['missing_disclosures']} "
                    "missing disclosures."
                )
            )
        )

        return {
            "compliance_results": compliance_results,
            "plan": plan,
            "workflow_trace": trace,
            "status": state.get("status", "compliance_completed"),
        }

    except Exception as exc:
        errors.append(f"Compliance: {str(exc)}")

        trace.append(
            make_trace(
                "Compliance",
                "failed",
                f"Compliance assessment failed: {str(exc)}"
            )
        )

        return {
            "compliance_results": {
                "status": "failed",
                "error": str(exc),
            },
            "errors": errors,
            "workflow_trace": trace,
            "status": "compliance_failed",
        }
