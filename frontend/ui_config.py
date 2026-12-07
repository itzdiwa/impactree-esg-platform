"""Static frontend configuration: paths, navigation and palette.

Nothing in this module touches Streamlit or the backend.
"""

from pathlib import Path

FRONTEND_DIR = Path(__file__).resolve().parent
PROJECT_ROOT = FRONTEND_DIR.parent

UPLOAD_DIR = PROJECT_ROOT / "data" / "uploads"
REPORT_DIR = PROJECT_ROOT / "data" / "reports"

ALLOWED_EXTENSIONS = (".pdf", ".docx", ".xlsx", ".xlsm")

APP_NAME = "Impactree"
APP_TAGLINE = "ESG Sustainability Intelligence Platform"

# id -> (sidebar label, page title, page subtitle)
# The sidebar label uses Streamlit Material icon shortcodes.
PAGES = {
    "dashboard": (
        ":material/space_dashboard:  Executive Dashboard",
        "Executive Dashboard",
        "Portfolio-level view of the latest ESG analysis run.",
    ),
    "documents": (
        ":material/document_scanner:  Document Intelligence",
        "Document Intelligence",
        "Upload ESG documents, run the analysis workflow and ask "
        "evidence-backed questions.",
    ),
    "analytics": (
        ":material/insights:  ESG Analytics",
        "ESG Analytics",
        "Environmental, Social and Governance indicators with "
        "calculations and source evidence.",
    ),
    "compliance": (
        ":material/verified_user:  Compliance & Disclosure",
        "Compliance & Disclosure",
        "Configured disclosure-completeness check. This is an evidence "
        "assessment, not a legal compliance determination.",
    ),
    "monitoring": (
        ":material/hub:  Agent Monitoring",
        "Agent Monitoring",
        "Execution plan, task status, workflow trace and verification "
        "results.",
    ),
    "reports": (
        ":material/summarize:  Reports",
        "Report Centre",
        "Generated JSON and Markdown reports with a full preview.",
    ),
}

DEFAULT_PAGE = "dashboard"

# Static platform facts (from the project README / qa_engine constants).
PLATFORM_FACTS = (
    ("Language model", "Llama 3.2 · 3B (Ollama)"),
    ("Embeddings", "nomic-embed-text"),
    ("Vector store", "ChromaDB"),
    ("Orchestration", "LangGraph"),
)

PILLAR_COLORS = {
    "Environmental": "#2F9E73",
    "Social": "#3E7BD1",
    "Governance": "#8B6BC4",
    "Unclassified": "#94A3B8",
}

EXAMPLE_QUESTIONS = (
    "Electricity consumption in FY2025?",
    "Scope 1 and Scope 2 emissions in FY2024?",
    "Women employees in FY2025?",
)
