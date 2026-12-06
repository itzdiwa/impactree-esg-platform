
from datetime import datetime, timezone


def orchestrator_agent(state: dict) -> dict:
    """
    Validate the Planner's execution plan and initialize
    the ESG workflow.
    """

    plan = state.get("plan", [])
    errors = list(state.get("errors", []))
    trace = list(state.get("workflow_trace", []))

    if not plan:
        trace.append({
            "agent": "Orchestrator",
            "event": "workflow_rejected",
            "message": "Cannot start workflow without a valid plan.",
            "timestamp": datetime.now(timezone.utc).isoformat()
        })

        return {
            "status": "failed",
            "errors": errors + ["Workflow plan is empty."],
            "workflow_trace": trace
        }

    # Validate task ordering and required fields.
    for expected_id, task in enumerate(plan, start=1):
        if task.get("task_id") != expected_id:
            errors.append("Invalid task ordering in workflow plan.")
            break

        if not task.get("agent") or not task.get("action"):
            errors.append(
                f"Task {expected_id} is missing required information."
            )
            break

    if errors:
        trace.append({
            "agent": "Orchestrator",
            "event": "workflow_rejected",
            "message": "Workflow plan validation failed.",
            "timestamp": datetime.now(timezone.utc).isoformat()
        })

        return {
            "status": "failed",
            "errors": errors,
            "workflow_trace": trace
        }

    trace.append({
        "agent": "Orchestrator",
        "event": "workflow_initialized",
        "message": (
            f"Workflow initialized with {len(plan)} planned tasks."
        ),
        "timestamp": datetime.now(timezone.utc).isoformat()
    })

    return {
        "status": "workflow_ready",
        "errors": [],
        "workflow_trace": trace
    }
