"""Frontend smoke tests (run with pytest).

They execute the real Streamlit script with ``streamlit.testing.v1.AppTest``
inside a temporary project root that contains the real frontend plus *stub*
``agents.esg_workflow`` / ``rag`` modules, so no Ollama or ChromaDB is needed.
This verifies frontend behaviour only — it is NOT a test of the real backend.
"""

from __future__ import annotations

import html
import os
import shutil
import sys
from pathlib import Path

import pytest

HERE = Path(__file__).resolve().parent
REAL_ROOT = Path(os.environ.get("IMPACTREE_PROJECT_ROOT", HERE.parents[1]))
sys.path.insert(0, str(HERE))

from fixture_backend import build_result, rag_answer  # noqa: E402
from streamlit.testing.v1 import AppTest  # noqa: E402

PAGES = {
    "dashboard": "Executive Dashboard",
    "documents": "Document Intelligence",
    "analytics": "ESG Analytics",
    "compliance": "Compliance & Disclosure",
    "monitoring": "Agent Monitoring",
    "reports": "Report Centre",
}

STUB_WORKFLOW = '''
import json, sys
from pathlib import Path
_FIXTURE = Path(__file__).resolve().parents[1] / "fixture_result.json"
def run_esg_workflow(document_paths, question=""):
    data = json.loads(_FIXTURE.read_text(encoding="utf-8"))
    if not question:
        data["rag_results"] = []
    return data
'''
STUB_RETRIEVER = 'COLLECTION_NAME = "esg_documents_lineage"\n'
STUB_QA = '''
import sys
sys.path.insert(0, %r)
from fixture_backend import rag_answer
def answer_question(question, top_k=5, collection_name=None):
    return rag_answer(question)
''' % str(HERE)


@pytest.fixture(scope="module")
def project(tmp_path_factory):
    import json

    root = tmp_path_factory.mktemp("impactree_project")
    shutil.copytree(
        REAL_ROOT / "frontend",
        root / "frontend",
        ignore=shutil.ignore_patterns("__pycache__")
    )

    (root / "data" / "reports").mkdir(parents=True)
    result = build_result(root / "data" / "reports")

    (root / "fixture_result.json").write_text(
        json.dumps(result, default=str),
        encoding="utf-8"
    )

    # Temporary agents package
    (root / "agents").mkdir()
    (root / "agents" / "__init__.py").write_text("", encoding="utf-8")
    (root / "agents" / "esg_workflow.py").write_text(
        STUB_WORKFLOW, encoding="utf-8"
    )
    shutil.copy(
        REAL_ROOT / "agents" / "report_generator.py",
        root / "agents" / "report_generator.py"
    )

    # Temporary RAG package
    (root / "rag").mkdir()
    (root / "rag" / "__init__.py").write_text("", encoding="utf-8")
    (root / "rag" / "retriever.py").write_text(
        STUB_RETRIEVER, encoding="utf-8"
    )
    (root / "rag" / "qa_engine.py").write_text(
    STUB_QA.replace("%r", repr(str(HERE)), 1),
    encoding="utf-8"
    )

    return root, result

@pytest.fixture(autouse=True)
def isolate_backend_imports(project, monkeypatch):
    root, _ = project

    # Prioritize the temporary test project
    monkeypatch.syspath_prepend(str(root))

    # Remove cached production modules
    for name in list(sys.modules):
        if (
            name == "agents"
            or name.startswith("agents.")
            or name == "rag"
            or name.startswith("rag.")
            or name == "backend_bridge"
        ):
            monkeypatch.delitem(sys.modules, name, raising=False)


def _app(root, **state):
    at = AppTest.from_file(str(root / "frontend" / "app.py"), default_timeout=60)
    for key, value in state.items():
        at.session_state[key] = value
    return at


def _no_exception(at):
    assert not at.exception, [e.value for e in at.exception]


def _text(at) -> str:
    parts = [m.value for m in at.markdown] + [m.value for m in at.caption]
    parts += [m.value for m in at.warning] + [m.value for m in at.error]
    return html.unescape("\n".join(str(p) for p in parts))


@pytest.mark.parametrize("page", list(PAGES))
def test_every_page_renders_empty_state(project, page):
    root, _ = project
    at = _app(root, nav_page=page).run()
    _no_exception(at)
    assert PAGES[page] in _text(at)


@pytest.mark.parametrize("page", list(PAGES))
def test_every_page_renders_with_result(project, page):
    root, result = project
    at = _app(root, nav_page=page, workflow_result=result).run()
    _no_exception(at)
    assert PAGES[page] in _text(at)


def test_dashboard_values_come_from_result(project):
    root, result = project
    at = _app(root, nav_page="dashboard", workflow_result=result).run()
    text = _text(at)
    assert "90%" in text  # completeness ring from compliance summary
    assert "Confirmed conflicts" in text
    assert "ESG score" not in text  # no invented score


def test_followup_and_abstention(project):
    root, result = project
    state = dict(nav_page="documents", workflow_result=result,
                 qa_entries=[], question_draft="What is the Scope 3 figure?")
    at = _app(root, **state).run()
    _no_exception(at)
    ask = next(b for b in at.button if b.key == "docs_ask_followup")
    assert not ask.disabled
    ask.click().run()
    _no_exception(at)
    assert at.session_state["qa_entries"][-1]["response"]["status"] == "no_evidence"
    assert "No supporting evidence found" in _text(at)


def test_run_analysis_persists_answer_across_pages(project):
    root, result = project
    staged = [{"uid": "abc123", "name": "esg_data_demo.xlsx", "size": 10, "data": b"x"}]
    at = _app(root, nav_page="documents", staged_files=staged,
              question_draft="What was the electricity consumption in FY2025?").run()
    run = next(b for b in at.button if b.key == "docs_run_analysis")
    assert not run.disabled
    run.click().run()
    _no_exception(at)
    assert at.session_state["workflow_result"]["status"] == "completed"
    assert at.session_state["qa_entries"][0]["response"]["status"] == "success"
    # Navigate away and back: question, queue and answer must persist.
    at.session_state["nav_page"] = "analytics"
    at.run()
    _no_exception(at)
    at.session_state["nav_page"] = "documents"
    at.run()
    _no_exception(at)
    assert at.text_area(key="question_input").value.startswith("What was the electricity")
    assert at.session_state["staged_files"]
    assert "Answered from evidence" in _text(at)


def test_widget_keys_unique_on_every_page(project):
    root, result = project
    for page in PAGES:
        at = _app(root, nav_page=page, workflow_result=result,
                  staged_files=[{"uid": "u1", "name": "a.pdf", "size": 1, "data": b"x"}]).run()
        _no_exception(at)  # DuplicateWidgetID would surface as an exception


def test_report_downloads_available(project):
    root, result = project
    at = _app(root, nav_page="reports", workflow_result=result).run()
    _no_exception(at)
    labels = " ".join(str(getattr(e, "proto", "")) for e in at.main)
    assert "Download JSON report" in labels and "Download Markdown report" in labels


def test_failed_workflow_shows_banner(project):
    root, result = project
    failed = dict(result, status="failed", errors=["Document extraction error for x.pdf: boom"])
    at = _app(root, nav_page="dashboard", workflow_result=failed).run()
    _no_exception(at)
    assert "boom" in _text(at)


def test_malformed_result_does_not_crash(project):
    root, _ = project
    weird = {"status": "completed", "plan": "oops", "evidence_records": [None, 3, {"metric": "X"}],
             "calculation_results": {"calculations": [None, {"metric": "Y"}]},
             "compliance_results": {"summary": {"disclosure_completeness_percent": "n/a"}},
             "workflow_trace": [{"timestamp": "garbage"}], "report": "bad"}
    for page in PAGES:
        at = _app(root, nav_page=page, workflow_result=weird).run()
        _no_exception(at)


def test_charts_handle_increase_and_decrease(project):
    """Regression: chart construction must work for mixed-sign changes."""
    root, result = project
    sys.path.insert(0, str(root / "frontend"))
    import importlib
    import types
    charts = importlib.import_module("components.charts")
    items = [
        {"metric": "A", "status": "calculated", "unit": "%", "value": -12.41,
         "previous_period": "FY 2024", "current_period": "FY 2025"},
        {"metric": "B", "status": "calculated", "unit": "%", "value": 8.5,
         "previous_period": "FY 2024", "current_period": "FY 2025"},
    ]
    chart = charts.change_chart(items)
    assert chart is not None
    chart.to_dict()  # forces Vega-Lite spec validation
    assert charts.change_chart([]) is None
    assert charts.ghg_chart([]) is None
