
from pathlib import Path
from datetime import datetime, timezone


def planner_agent(state: dict) -> dict:
    """
    Analyze the request and create an ESG processing plan.
    """

    document_paths = state.get("document_paths", [])
    question = state.get("question", "")

    tasks = []

    if not document_paths:
        return {
            "plan": [],
            "status": "needs_documents",
            "workflow_trace": [
                {
                    "agent": "Planner",
                    "event": "planning_failed",
                    "message": "No documents were provided.",
                    "timestamp": datetime.now(timezone.utc).isoformat()
                }
            ]
        }

    # Validate supplied document paths.
    valid_documents = []
    errors = []

    for file_path in document_paths:
        path = Path(file_path)

        if not path.exists():
            errors.append(f"Document not found: {file_path}")
            continue

        if path.suffix.lower() not in {
            ".pdf", ".docx", ".xlsx", ".xlsm"
        }:
            errors.append(
                f"Unsupported document format: {path.name}"
            )
            continue

        valid_documents.append(str(path))

    if not valid_documents:
        return {
            "plan": [],
            "errors": errors,
            "status": "invalid_documents",
            "workflow_trace": [
                {
                    "agent": "Planner",
                    "event": "planning_failed",
                    "message": "No valid ESG documents were found.",
                    "timestamp": datetime.now(timezone.utc).isoformat()
                }
            ]
        }

    
    # Build the processing plan.
    tasks = [
        {
            "task_id": 1,
            "agent": "Document Extraction",
            "action": "Extract text, tables and structured data",
            "status": "pending"
        },
        {
            "task_id": 2,
            "agent": "ESG Mapping",
            "action": "Classify document content into ESG categories",
            "status": "pending"
        },
        {
            "task_id": 3,
            "agent": "Evidence Extraction",
            "action": "Extract ESG metrics and source references",
            "status": "pending"
        },
        {
            "task_id": 4,
            "agent": "Conflict Detection",
            "action": "Compare evidence across documents",
            "status": "pending"
        },
        {
            "task_id": 5,
            "agent": "Calculation",
            "action": "Calculate ESG metrics and year-over-year changes",
            "status": "pending"
        },
        {
            "task_id": 6,
            "agent": "RAG",
            "action": "Index documents and retrieve supporting evidence",
            "status": "pending"
        },
        {
            "task_id": 7,
            "agent": "Verification",
            "action": "Validate evidence, calculations and source references",
            "status": "pending"
        },
        {
            "task_id": 8,
            "agent": "Compliance",
            "action": "Assess ESG disclosure completeness and identify missing information",
            "status": "pending"
        },
        {
            "task_id": 9,
            "agent": "Report Generation",
            "action": "Prepare the final ESG analysis report",
            "status": "pending"
        }
    ]


    trace = {
        "agent": "Planner",
        "event": "plan_created",
        "message": f"Created a plan containing {len(tasks)} tasks.",
        "document_count": len(valid_documents),
        "timestamp": datetime.now(timezone.utc).isoformat()
    }

    return {
        "document_paths": valid_documents,
        "question": question,
        "plan": tasks,
        "errors": errors,
        "status": "planned",
        "workflow_trace": [trace]
    }
