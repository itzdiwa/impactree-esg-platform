
from langgraph.graph import StateGraph, START, END

from agents.workflow_state import ESGWorkflowState
from agents.planner import planner_agent
from agents.orchestrator import orchestrator_agent

from agents.specialist_agents import (
    document_extraction_node,
    esg_mapping_node,
    evidence_extraction_node,
    conflict_detection_node,
    calculation_node,
    rag_node,
    verification_node,
    report_generation_node,
    compliance_node,
)


def route_after_orchestrator(state: dict) -> str:
    return (
        "continue"
        if state.get("status") == "workflow_ready"
        else "stop"
    )


def route_after_extraction(state: dict) -> str:
    return (
        "continue"
        if state.get("extracted_documents")
        else "stop"
    )


def build_esg_workflow():

    workflow = StateGraph(ESGWorkflowState)

    # Register agents.
    workflow.add_node("planner", planner_agent)
    workflow.add_node("orchestrator", orchestrator_agent)

    workflow.add_node(
        "document_extraction",
        document_extraction_node
    )

    workflow.add_node("esg_mapping", esg_mapping_node)

    workflow.add_node(
        "evidence_extraction",
        evidence_extraction_node
    )

    workflow.add_node(
        "conflict_detection",
        conflict_detection_node
    )

    workflow.add_node("calculation", calculation_node)
    workflow.add_node("rag", rag_node)
    workflow.add_node("verification", verification_node)
    workflow.add_node("compliance", compliance_node)

    # New Report Generation Agent.
    workflow.add_node(
        "report_generation",
        report_generation_node
    )

    # Planning and orchestration.
    workflow.add_edge(START, "planner")
    workflow.add_edge("planner", "orchestrator")

    workflow.add_conditional_edges(
        "orchestrator",
        route_after_orchestrator,
        {
            "continue": "document_extraction",
            "stop": END,
        },
    )

    # Document processing.
    workflow.add_conditional_edges(
        "document_extraction",
        route_after_extraction,
        {
            "continue": "esg_mapping",
            "stop": END,
        },
    )

    workflow.add_edge("esg_mapping", "evidence_extraction")

    workflow.add_edge(
        "evidence_extraction",
        "conflict_detection"
    )

    # Calculation, retrieval, verification and reporting.
    workflow.add_edge("conflict_detection", "calculation")
    workflow.add_edge("calculation", "rag")
    workflow.add_edge("rag", "verification")
    workflow.add_edge("verification", "compliance")
    workflow.add_edge("compliance", "report_generation")
    workflow.add_edge("report_generation", END)

    return workflow.compile()


# Compile workflow.
esg_workflow = build_esg_workflow()


def run_esg_workflow(
    document_paths: list[str],
    question: str = "",
) -> dict:

    initial_state = {
        "document_paths": document_paths,
        "question": question,

        "plan": [],

        "extracted_documents": [],
        "extraction_results": [],

        "esg_classification": {},
        "evidence_records": [],
        "conflict_results": {},
        "calculation_results": {},

        "rag_index_results": [],
        "rag_results": [],

        "verification_results": {},
        "report_generation_results": {},
        "report": {},

        "workflow_trace": [],
        "errors": [],
        "status": "started",

        "compliance_results": {},
    }

    return esg_workflow.invoke(initial_state)
