
from typing import Any, TypedDict


class ESGWorkflowState(TypedDict, total=False):
    # User request
    question: str
    document_paths: list[str]

    # Planning
    plan: list[dict[str, Any]]

    # Document processing
    extracted_documents: list[dict[str, Any]]
    extraction_results: list[dict[str, Any]]

    # ESG analysis
    esg_classification: dict[str, Any]
    evidence_records: list[dict[str, Any]]
    conflict_results: dict[str, Any]
    calculation_results: dict[str, Any]

    # RAG
    rag_index_results: list[dict[str, Any]]
    rag_results: list[dict[str, Any]]

    # Reporting and verification
    verification_results: dict[str, Any]
    compliance_results: dict[str, Any]
    report_generation_results: dict[str, Any]
    report: dict[str, Any]

    

    # Monitoring
    workflow_trace: list[dict[str, Any]]
    errors: list[str]
    status: str
