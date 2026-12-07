"""TEST-ONLY fixture builder. Not used by the application.

Builds a workflow result shaped like ``run_esg_workflow`` output by running the
project's REAL deterministic pieces:

* calculations.esg_calculator.run_esg_calculations
* the verification functions in agents.specialist_agents
* agents.report_generator.build_esg_report / save_esg_report

Evidence records, conflict results, compliance results, classification and RAG
answers are SYNTHETIC and only follow the schemas visible in the supplied
source. They contain made-up numbers for UI testing and must never be shown
as real company data.
"""

from __future__ import annotations

import importlib.util
import os
import sys
from pathlib import Path
from unittest.mock import MagicMock, patch

PROJECT_ROOT = Path(
    os.environ.get("IMPACTREE_PROJECT_ROOT", Path(__file__).resolve().parents[2])
)
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))


def _record(metric, value, unit, period, filename, **location):
    return {
        "metric": metric, "value": value, "unit": unit,
        "reporting_period": period, "status": "extracted",
        "source": {"filename": filename, **location},
    }


def synthetic_evidence() -> list[dict]:
    x = "esg_data_demo.xlsx"
    return [
        _record("Scope 1 Emissions", 100.0, "tCO2e", "FY 2024", x, sheet="Environment", row=2),
        _record("Scope 1 Emissions", 90.0, "tCO2e", "FY 2025", x, sheet="Environment", row=2),
        _record("Scope 2 Emissions", 45.0, "tCO2e", "FY 2024", x, sheet="Environment", row=3),
        _record("Scope 2 Emissions", 37.0, "tCO2e", "FY 2025", x, sheet="Environment", row=3),
        _record("Electricity Consumption", 140000.0, "kWh", "FY 2024", x, sheet="Environment", row=4),
        _record("Electricity Consumption", 125000.0, "kWh", "FY 2025", x, sheet="Environment", row=4),
        _record("Women Employees", 90.0, "employees", "FY 2024", x, sheet="Social", row=2),
        _record("Women Employees", 110.0, "employees", "FY 2025", x, sheet="Social", row=2),
        _record("Total Employees", 220.0, "employees", "FY 2024", x, sheet="Social", row=3),
        _record("Total Employees", 250.0, "employees", "FY 2025", x, sheet="Social", row=3),
        _record("Independent Directors", 4.0, "directors", "FY 2025", "policy_demo.docx", table=1, row=2),
        # Two sources disagree -> confirmed conflict.
        _record("Renewable Energy Share", 30.0, "%", "FY 2025", "policy_demo.docx", table=2, row=3),
        _record("Renewable Energy Share", 32.0, "%", "FY 2025", "report_demo.pdf", page=7),
    ]


def build_result(report_dir: Path) -> dict:
    heavy = {
        name: MagicMock()
        for name in (
            "compliance", "compliance.compliance_checker", "agents.esg_mapper",
            "agents.evidence_extractor", "agents.conflict_detector",
            "extraction", "extraction.document_processor",
            "rag", "rag.retriever", "rag.qa_engine",
        )
    }
    with patch.dict(sys.modules, heavy):
        spec = importlib.util.spec_from_file_location(
            "_real_specialist_agents", PROJECT_ROOT / "agents" / "specialist_agents.py"
        )
        agents = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(agents)

    from agents.report_generator import build_esg_report, save_esg_report
    from calculations.esg_calculator import run_esg_calculations

    evidence = synthetic_evidence()
    calculations = run_esg_calculations(evidence)

    conflicts = {
        "summary": {"total_comparisons": 7, "single_source": 5, "corroborated": 0,
                    "conflicts": 1, "requires_review": 1},
        "comparisons": [
            {"metric": "Renewable Energy Share", "reporting_period": "FY 2025", "unit": "%",
             "status": "conflict", "requires_review": True,
             "values": [30.0, 32.0], "sources": ["policy_demo.docx", "report_demo.pdf"]},
            {"metric": "Scope 1 Emissions", "reporting_period": "FY 2025", "unit": "tCO2e",
             "status": "single_source", "requires_review": False},
        ],
    }
    compliance = {
        "status": "completed",
        "summary": {"total_expected_metrics": 10, "disclosed_metrics": 9,
                    "missing_disclosures": 1, "items_requiring_review": 1,
                    "disclosure_completeness_percent": 90.0},
        "disclosed": [{"metric": "Scope 1 Emissions"}, {"metric": "Scope 2 Emissions"},
                      {"metric": "Electricity Consumption"}, {"metric": "Renewable Energy Share"}],
        "missing": [{"metric": "Scope 3 GHG Emissions", "reason": "No matching evidence found"}],
        "review_required": [{"metric": "Renewable Energy Share",
                             "reason": "Sources report different values"}],
        "disclaimer": "Missing evidence is not, by itself, non-compliance.",
    }
    rag_index = [
        {"status": "success", "indexed_count": 12},
        {"status": "success", "indexed_count": 8},
    ]
    rag_results = [rag_answer("What was the electricity consumption in FY2025?")]

    ev_pass, ev_warn, ev_fail = agents.verify_evidence_records(evidence)
    c_pass, c_warn, c_fail = agents.verify_calculations(calculations)
    k_pass, k_warn, k_fail = agents.verify_conflict_results(conflicts)
    passed = ev_pass + c_pass + k_pass
    warnings = ev_warn + c_warn + k_warn + [
        "No structured ESG metrics were extracted from scanned_demo.pdf. "
        "This does not establish non-compliance."
    ]
    failed = ev_fail + c_fail + k_fail
    verification = {
        "overall_status": "failed" if failed else "passed_with_warnings",
        "passed": passed, "warnings": warnings, "failed_checks": failed,
        "summary": {"total_passed": len(passed), "total_warnings": len(warnings),
                    "total_failed": len(failed)},
    }

    plan_names = ["Document Extraction", "ESG Mapping", "Evidence Extraction",
                  "Conflict Detection", "Calculation", "RAG", "Verification",
                  "Compliance", "Report Generation"]
    plan = [{"agent": n, "status": "completed"} for n in plan_names]
    trace = []
    for i, name in enumerate(plan_names):
        trace.append({"agent": name, "event": "completed",
                      "message": f"{name} finished.",
                      "timestamp": f"2026-01-01T10:00:{i * 3:02d}+00:00"})

    classification = {
        "esg_data_demo.xlsx": {"categories": {"Environmental": 9, "Social": 6, "Governance": 1}},
        "policy_demo.docx": {"categories": {"Governance": 5, "Environmental": 2}},
    }
    state = {
        "status": "completed", "plan": plan, "workflow_trace": trace, "errors": [],
        "extracted_documents": [{"filename": "esg_data_demo.xlsx"}, {"filename": "policy_demo.docx"}],
        "extraction_results": [
            {"filename": "esg_data_demo.xlsx", "total_evidence_records": 10, "status": "success"},
            {"filename": "policy_demo.docx", "total_evidence_records": 2, "status": "success"},
            {"filename": "report_demo.pdf", "total_evidence_records": 1, "status": "success"},
        ],
        "esg_classification": classification, "evidence_records": evidence,
        "conflict_results": conflicts, "calculation_results": calculations,
        "rag_index_results": rag_index, "rag_results": rag_results,
        "verification_results": verification, "compliance_results": compliance,
    }
    report = build_esg_report(state)
    files = save_esg_report(report, output_dir=str(report_dir))
    state["report"] = report
    state["report_generation_results"] = {"status": files["status"], "report": report, "files": files}
    return state


def rag_answer(question: str) -> dict:
    q = question.lower()
    if "scope 3" in q:
        return {"question": question, "answer": "I could not find relevant evidence in the indexed documents.",
                "sources": [], "retrieved_evidence": [], "status": "no_evidence", "answer_method": "none"}
    if "electricity" in q:
        ref = "esg_data_demo.xlsx — Sheet Environment, Row 4"
        return {
            "question": question,
            "answer": "Based on the retrieved tabular evidence for FY2025:\n\n- **Electricity Consumption (kWh) (FY2025):** 125000 kWh\n\n**Sources:**\n- " + ref,
            "sources": ["esg_data_demo.xlsx"], "source_references": [ref],
            "retrieved_evidence": [{"text": "Sheet: Environment | Row 4: Electricity Consumption (kWh) | 140000 | 125000",
                                    "metadata": {"filename": "esg_data_demo.xlsx", "sheet_name": "Environment", "row_number": 4},
                                    "distance": 0.21}],
            "status": "success", "answer_method": "deterministic_tabular_extraction",
        }
    return {"question": question, "answer": "The policy describes a board-level sustainability committee.\n\n**Sources:**\n- policy_demo.docx — Paragraph 4",
            "sources": ["policy_demo.docx"], "source_references": ["policy_demo.docx — Paragraph 4"],
            "retrieved_evidence": [], "status": "success", "answer_method": "llm_fallback"}
