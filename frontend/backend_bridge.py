"""The ONLY frontend module that imports backend code.

Backend files are used read-only; nothing here modifies them.
Imports are guarded so a backend import problem (for example a missing
dependency) is reported inside the UI instead of crashing the app.
"""

from __future__ import annotations

WORKFLOW_IMPORT_ERROR: str | None = None
QA_IMPORT_ERROR: str | None = None

try:
    from agents.esg_workflow import run_esg_workflow
except Exception as exc:  # pragma: no cover - depends on environment
    run_esg_workflow = None
    WORKFLOW_IMPORT_ERROR = f"{type(exc).__name__}: {exc}"

try:
    from rag.qa_engine import answer_question
    from rag.retriever import COLLECTION_NAME
except Exception as exc:  # pragma: no cover - depends on environment
    answer_question = None
    COLLECTION_NAME = None
    QA_IMPORT_ERROR = f"{type(exc).__name__}: {exc}"

try:
    from agents.report_generator import format_markdown_report
except Exception:  # pragma: no cover
    format_markdown_report = None


def workflow_available() -> bool:
    return run_esg_workflow is not None


def followup_available() -> bool:
    return answer_question is not None and COLLECTION_NAME is not None


def run_workflow(document_paths: list[str], question: str = "") -> dict:
    """Invoke the existing workflow with its real signature."""
    if run_esg_workflow is None:
        raise RuntimeError(
            "The ESG workflow could not be imported: "
            f"{WORKFLOW_IMPORT_ERROR}"
        )
    output = run_esg_workflow(
        document_paths=document_paths,
        question=question,
    )
    if not isinstance(output, dict):
        raise ValueError("The ESG workflow did not return a valid result.")
    return output


def ask_question(question: str) -> dict:
    """Ask a follow-up question using the existing RAG engine.

    Uses the same collection the workflow's RAG node indexes into, so the
    answer comes from the same retrieval and abstention logic.
    """
    if not followup_available():
        raise RuntimeError(
            "The RAG engine could not be imported: " f"{QA_IMPORT_ERROR}"
        )
    response = answer_question(question, collection_name=COLLECTION_NAME)
    if not isinstance(response, dict):
        raise ValueError("The RAG engine did not return a valid answer.")
    return response
