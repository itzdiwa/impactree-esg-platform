
import sys
import json
import uuid
from pathlib import Path

import streamlit as st
import pandas as pd

# --------------------------------------------------
# PROJECT CONFIGURATION
# --------------------------------------------------

PROJECT_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(PROJECT_ROOT))

from agents.esg_workflow import run_esg_workflow


UPLOAD_DIR = PROJECT_ROOT / "data" / "uploads"
REPORT_DIR = PROJECT_ROOT / "data" / "reports"

UPLOAD_DIR.mkdir(parents=True, exist_ok=True)
REPORT_DIR.mkdir(parents=True, exist_ok=True)


# --------------------------------------------------
# PAGE CONFIGURATION
# --------------------------------------------------

st.set_page_config(
    page_title="Impactree ESG Intelligence",
    page_icon="🌱",
    layout="wide",
    initial_sidebar_state="expanded"
)


# --------------------------------------------------
# CUSTOM STYLING
# --------------------------------------------------

st.markdown("""
<style>
    .main {
        background-color: #f7f9fc;
    }

    .block-container {
        padding-top: 1.5rem;
    }

    .dashboard-title {
        font-size: 30px;
        font-weight: 700;
        color: #14532d;
    }

    .dashboard-subtitle {
        color: #64748b;
        font-size: 15px;
    }

    div[data-testid="stMetric"] {
        background-color: white;
        padding: 18px;
        border-radius: 12px;
        border: 1px solid #e2e8f0;
    }

    .section-title {
        color: #14532d;
        font-weight: 650;
        font-size: 21px;
    }
</style>
""", unsafe_allow_html=True)


# --------------------------------------------------
# SESSION STATE
# --------------------------------------------------

if "workflow_result" not in st.session_state:
    st.session_state.workflow_result = None

if "uploaded_paths" not in st.session_state:
    st.session_state.uploaded_paths = []


# --------------------------------------------------
# HELPER FUNCTIONS
# --------------------------------------------------

def safe_dict(value):
    return value if isinstance(value, dict) else {}


def safe_list(value):
    return value if isinstance(value, list) else []


def save_uploaded_documents(files):
    saved_paths = []

    for uploaded_file in files:
        extension = Path(uploaded_file.name).suffix.lower()

        if extension not in [".pdf", ".docx", ".xlsx", ".xlsm"]:
            continue

        unique_name = (
            f"{Path(uploaded_file.name).stem}_"
            f"{uuid.uuid4().hex[:8]}{extension}"
        )

        destination = UPLOAD_DIR / unique_name

        with open(destination, "wb") as file:
            file.write(uploaded_file.getvalue())

        saved_paths.append(str(destination))

    return saved_paths


def flatten_evidence(records):
    rows = []

    for record in safe_list(records):
        if not isinstance(record, dict):
            continue

        source = safe_dict(record.get("source"))

        rows.append({
            "Metric": record.get("metric", "Unknown"),
            "Value": record.get("value"),
            "Unit": record.get("unit"),
            "Reporting Period": record.get("reporting_period"),
            "Source": source.get(
                "filename",
                record.get("source_filename", "Unknown")
            ),
            "Sheet": source.get("sheet_name"),
            "Page": source.get("page_number"),
            "Table": source.get("table_number"),
            "Row": source.get("row_number"),
        })

    return pd.DataFrame(rows)


def display_calculations(calculation_results):
    items = calculation_results.get(
        "calculations",
        calculation_results.get("results", [])
    )

    if not isinstance(items, list) or not items:
        st.info("No calculation details available.")
        return

    rows = []

    for item in items:
        if not isinstance(item, dict):
            continue

        rows.append({
            "Metric": item.get(
                "metric",
                item.get("name", "Unknown")
            ),
            "Value": item.get("value"),
            "Unit": item.get("unit"),
            "Period": item.get("reporting_period"),
            "Status": item.get("status", "calculated"),
        })

    if rows:
        st.dataframe(
            pd.DataFrame(rows),
            use_container_width=True,
            hide_index=True
        )

def display_kpi(label, value):
    st.markdown(
        f"""
        <div style="
            background-color: #ffffff;
            border: 1px solid #e2e8f0;
            border-radius: 12px;
            padding: 18px;
            min-height: 105px;
        ">
            <div style="
                color: #64748b;
                font-size: 14px;
                margin-bottom: 10px;
            ">{label}</div>
            <div style="
                color: #14532d;
                font-size: 28px;
                font-weight: 700;
            ">{value}</div>
        </div>
        """,
        unsafe_allow_html=True
    )

# --------------------------------------------------
# SIDEBAR
# --------------------------------------------------

with st.sidebar:
    st.title("🌱 Impactree")

    st.caption("ESG Sustainability Intelligence Platform")

    st.divider()

    page = st.radio(
        "Navigation",
        [
            "Dashboard",
            "Document Analysis",
            "ESG Analytics",
            "Compliance",
            "Agent Monitoring",
            "Reports"
        ]
    )

    st.divider()

    st.markdown("### Platform Information")
    st.write("**AI Model:** Llama 3.2")
    st.write("**Orchestration:** LangGraph")
    st.write("**Vector Database:** ChromaDB")
    st.write("**Frontend:** Streamlit")

    if st.button("Clear current results", use_container_width=True):
        st.session_state.workflow_result = None
        st.session_state.uploaded_paths = []
        st.rerun()


# --------------------------------------------------
# HEADER
# --------------------------------------------------

st.markdown(
    '<div class="dashboard-title">'
    'Impactree ESG Intelligence Platform'
    '</div>',
    unsafe_allow_html=True
)

st.markdown(
    '<div class="dashboard-subtitle">'
    'Autonomous Multi-Agent AI for ESG Reporting'
    '</div>',
    unsafe_allow_html=True
)

st.divider()


# --------------------------------------------------
# GET WORKFLOW DATA
# --------------------------------------------------

result = st.session_state.workflow_result

if result:
    result = safe_dict(result)

    extraction = safe_list(result.get("extraction_results"))
    evidence = safe_list(result.get("evidence_records"))

    calculations = safe_dict(result.get("calculation_results"))
    conflicts = safe_dict(result.get("conflict_results"))
    verification = safe_dict(result.get("verification_results"))
    compliance = safe_dict(result.get("compliance_results"))
    report_result = safe_dict(
        result.get("report_generation_results")
    )

    conflict_summary = safe_dict(conflicts.get("summary"))
    calculation_summary = safe_dict(calculations.get("summary"))
    compliance_summary = safe_dict(compliance.get("summary"))


# ==================================================
# PAGE 1: DASHBOARD
# ==================================================

if page == "Dashboard":

    st.markdown("## ESG Overview")

    if not result:
        st.info(
            "Upload your ESG documents and run an analysis "
            "to view the dashboard."
        )

    else:
        col1, col2, col3, col4 = st.columns(4)

        col1.metric(
            "Documents Processed",
            len(extraction)
        )

        col2.metric(
            "Evidence Records",
            len(evidence)
        )

        col3.metric(
            "Successful Calculations",
            calculation_summary.get("successful", 0)
        )

        col4.metric(
            "Confirmed Conflicts",
            conflict_summary.get("conflicts", 0)
        )

        st.divider()

        left, right = st.columns(2)

        with left:
            st.markdown("### Workflow Status")

            st.success(
                f"Workflow: {result.get('status', 'Unknown')}"
            )

            st.write(
                "Verification:",
                verification.get("overall_status", "Not available")
            )

            st.write(
                "Compliance Assessment:",
                compliance.get("status", "Not available")
            )

        with right:
            st.markdown("### Disclosure Completeness")

            completeness = compliance_summary.get(
                "disclosure_completeness_percent", 0
            )

            st.metric(
                "Completeness",
                f"{completeness}%"
            )

            st.progress(
                max(0, min(float(completeness) / 100, 1))
            )

            st.write(
                f"Disclosed: "
                f"{compliance_summary.get('disclosed_metrics', 0)}"
            )

            st.write(
                f"Missing: "
                f"{compliance_summary.get('missing_disclosures', 0)}"
            )

        st.divider()

        st.markdown("### Recent Evidence")

        evidence_df = flatten_evidence(evidence)

        if not evidence_df.empty:
            st.dataframe(
                evidence_df.head(10),
                use_container_width=True,
                hide_index=True
            )


# ==================================================
# PAGE 2: DOCUMENT ANALYSIS
# ==================================================

elif page == "Document Analysis":

    st.markdown("## ESG Document Analysis")

    st.write(
        "Upload company sustainability documents "
        "to begin automated ESG analysis."
    )

    uploaded_files = st.file_uploader(
        "Upload ESG Documents",
        type=["pdf", "docx", "xlsx", "xlsm"],
        accept_multiple_files=True
    )

    if uploaded_files:
        st.write("### Selected Documents")

        for file in uploaded_files:
            st.write(f"📄 {file.name}")

    question = st.text_input(
        "Ask an ESG question (optional)",
        placeholder="What was the electricity consumption in FY2025?"
    )

    if st.button(
        "🚀 Run ESG Analysis",
        type="primary",
        use_container_width=True,
        disabled=not uploaded_files
    ):

        with st.spinner(
            "Running ESG multi-agent workflow. Please wait..."
        ):

            try:
                paths = save_uploaded_documents(uploaded_files)

                if not paths:
                    st.error("No valid documents were saved.")

                else:
                    st.session_state.uploaded_paths = paths

                    workflow_result = run_esg_workflow(
                        document_paths=paths,
                        question=question
                    )

                    st.session_state.workflow_result = workflow_result

                    st.success("ESG analysis completed!")

                    st.rerun()

            except Exception as error:
                st.error(
                    f"Workflow execution failed: {error}"
                )

    if result:
        st.divider()

        st.markdown("### Latest Analysis")

        st.success(
            f"Status: {result.get('status', 'Unknown')}"
        )

        st.write(
            f"Documents processed: {len(extraction)}"
        )

        st.write(
            f"Evidence records: {len(evidence)}"
        )


# ==================================================
# PAGE 3: ESG ANALYTICS
# ==================================================

elif page == "ESG Analytics":

    st.markdown("## ESG Analytics")

    if not result:
        st.info("Run an ESG analysis to view analytics.")

    else:
        st.markdown("### Calculation Summary")

        col1, col2, col3 = st.columns(3)

        with col1:
            display_kpi(
                "Total Calculations",
                calculation_summary.get("total_calculations", 0)
            )

        with col2:
            display_kpi(
                "Successful",
                calculation_summary.get("successful", 0)
            )

        with col3:
            display_kpi(
                "Incomplete / Ambiguous",
                calculation_summary.get("incomplete_or_ambiguous", 0)
            )

        st.divider()

        display_calculations(calculations)

        st.markdown("### Extracted ESG Evidence")

        evidence_df = flatten_evidence(evidence)

        if not evidence_df.empty:
            st.dataframe(
                evidence_df,
                use_container_width=True,
                hide_index=True
            )

        else:
            st.info("No evidence records found.")


# ==================================================
# PAGE 4: COMPLIANCE
# ==================================================

elif page == "Compliance":

    st.markdown("## ESG Disclosure Completeness")

    if not result:
        st.info("Run an ESG analysis to view compliance findings.")

    else:
        col1, col2, col3, col4 = st.columns(4)

        with col1:
            display_kpi(
                "Expected Metrics",
                compliance_summary.get("total_expected_metrics", 0)
            )

        with col2:
            display_kpi(
                "Disclosed",
                compliance_summary.get("disclosed_metrics", 0)
            )

        with col3:
            display_kpi(
                "Missing",
                compliance_summary.get("missing_disclosures", 0)
            )

        with col4:
            display_kpi(
                "Manual Reviews",
                compliance_summary.get("items_requiring_review", 0)
            )

        completeness = compliance_summary.get(
            "disclosure_completeness_percent", 0
        )

        st.markdown("### Disclosure Completeness")

        st.progress(
            max(0, min(float(completeness) / 100, 1))
        )

        st.write(f"Completeness: {completeness}%")

        st.divider()

        st.markdown("### Disclosed Metrics")

        disclosed = safe_list(compliance.get("disclosed"))

        if disclosed:
            st.dataframe(
                pd.DataFrame(disclosed),
                use_container_width=True,
                hide_index=True
            )
        else:
            st.info("No disclosed metrics available.")

        st.markdown("### Missing Disclosures")

        missing = safe_list(compliance.get("missing"))

        if missing:
            st.dataframe(
                pd.DataFrame(missing),
                use_container_width=True,
                hide_index=True
            )
        else:
            st.success("No missing disclosures identified.")

        st.markdown("### Items Requiring Manual Review")

        review = safe_list(compliance.get("review_required"))

        if review:
            st.dataframe(
                pd.DataFrame(review),
                use_container_width=True,
                hide_index=True
            )
        else:
            st.success("No manual review items identified.")

        st.caption(compliance.get("disclaimer", ""))


# ==================================================
# PAGE 5: AGENT MONITORING
# ==================================================

elif page == "Agent Monitoring":

    st.markdown("## Agent Monitoring")

    if not result:
        st.info("Run an ESG analysis to monitor agent execution.")

    else:
        plan = safe_list(result.get("plan"))

        st.markdown("### Execution Plan")

        if plan:
            for task in plan:
                if not isinstance(task, dict):
                    continue

                task_name = task.get("agent", "Unknown")
                task_status = task.get("status", "unknown")

                if task_status == "completed":
                    st.success(f"✓ {task_name} — {task_status}")

                elif task_status == "failed":
                    st.error(f"✗ {task_name} — {task_status}")

                else:
                    st.warning(f"○ {task_name} — {task_status}")

        st.divider()

        st.markdown("### Workflow Trace")

        traces = safe_list(result.get("workflow_trace"))

        if traces:
            st.dataframe(
                pd.DataFrame(traces),
                use_container_width=True,
                hide_index=True
            )
        else:
            st.warning(
                "No workflow trace events are available. "
                "The execution plan above shows task statuses."
            )

        errors = safe_list(result.get("errors"))

        if errors:
            st.markdown("### Workflow Errors")

            for error in errors:
                st.error(str(error))
        else:
            st.success("No workflow errors reported.")


# ==================================================
# PAGE 6: REPORTS
# ==================================================

elif page == "Reports":

    st.markdown("## ESG Analysis Reports")

    if not result:
        st.info("Run an ESG analysis to generate reports.")

    else:
        st.success("Report generation results are available.")

        files = safe_dict(report_result.get("files"))

        json_path = files.get(
            "json_path",
            str(REPORT_DIR / "ESG_Analysis_Report.json")
        )

        markdown_path = files.get(
            "markdown_path",
            str(REPORT_DIR / "ESG_Analysis_Report.md")
        )

        json_file = Path(json_path)
        markdown_file = Path(markdown_path)

        if json_file.exists():

            with open(json_file, "rb") as file:
                st.download_button(
                    "⬇ Download JSON Report",
                    data=file.read(),
                    file_name="ESG_Analysis_Report.json",
                    mime="application/json",
                    use_container_width=True
                )

        else:
            st.warning("JSON report file not found.")

        if markdown_file.exists():

            with open(markdown_file, "rb") as file:
                markdown_data = file.read()

            st.download_button(
                "⬇ Download Markdown Report",
                data=markdown_data,
                file_name="ESG_Analysis_Report.md",
                mime="text/markdown",
                use_container_width=True
            )

            st.markdown("### Report Preview")

            st.markdown(
                markdown_data.decode("utf-8")
            )

        else:
            st.warning("Markdown report file not found.")

        st.divider()

        st.markdown("### Raw Structured Report")

        report_data = safe_dict(result.get("report"))

        if report_data:
            with st.expander("View JSON data"):
                st.json(report_data)


# --------------------------------------------------
# FOOTER
# --------------------------------------------------

st.divider()

st.caption(
    "Impactree ESG Sustainability Intelligence Platform | "
    "Powered by LangGraph, Ollama, ChromaDB and Streamlit"
)
