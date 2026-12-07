"""Impactree ESG Intelligence Platform — Streamlit entry point.

Run from the project root:

    streamlit run frontend/app.py

Backend packages (agents/, extraction/, rag/, calculations/, compliance/,
database/) are imported unchanged through ``backend_bridge``.
"""

import sys
from pathlib import Path

FRONTEND_DIR = Path(__file__).resolve().parent
PROJECT_ROOT = FRONTEND_DIR.parent

# Project root first (backend packages), then the frontend folder so that its
# modules take precedence if a name ever collides.
for _path in (str(PROJECT_ROOT), str(FRONTEND_DIR)):
    if _path in sys.path:
        sys.path.remove(_path)
    sys.path.insert(0, _path)

import streamlit as st  # noqa: E402

# set_page_config must be the first Streamlit command.
st.set_page_config(
    page_title="Impactree ESG Intelligence",
    page_icon="🌱",
    layout="wide",
    initial_sidebar_state="expanded",
)

from components.header import render_header  # noqa: E402
from components.sidebar import render_sidebar  # noqa: E402
from esg_data import AnalysisView  # noqa: E402
from ui_config import UPLOAD_DIR, REPORT_DIR  # noqa: E402
from ui_state import init_state  # noqa: E402
from ui_theme import inject_theme  # noqa: E402
from views import (  # noqa: E402
    agent_monitoring,
    compliance,
    dashboard,
    document_analysis,
    esg_analytics,
    reports,
)

UPLOAD_DIR.mkdir(parents=True, exist_ok=True)
REPORT_DIR.mkdir(parents=True, exist_ok=True)

ROUTES = {
    "dashboard": dashboard.render,
    "documents": document_analysis.render,
    "analytics": esg_analytics.render,
    "compliance": compliance.render,
    "monitoring": agent_monitoring.render,
    "reports": reports.render,
}


def main() -> None:
    init_state()
    inject_theme()

    view = AnalysisView(st.session_state.get("workflow_result"))
    page_id = render_sidebar(view)
    render_header(page_id, view)
    ROUTES.get(page_id, dashboard.render)(view)

    st.divider()
    st.caption(
        "Impactree ESG Sustainability Intelligence Platform · LangGraph · Ollama · "
        "ChromaDB · Streamlit. Outputs support, and do not replace, qualified human review."
    )


main()
