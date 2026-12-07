"""Page 2 — Document Intelligence.

Flow: queue documents -> (optionally) type a question -> Run ESG Analysis
(existing LangGraph workflow, which also answers the question through RAG)
-> review answer, evidence and lineage. Follow-up questions call the same
RAG engine directly against the already-indexed collection.
"""

from __future__ import annotations

import time
import uuid
from datetime import datetime
from pathlib import Path

import streamlit as st

import backend_bridge
from components.common import (
    badge, banner, empty_state, esc, icon, panel_header, render_html,
    section_title, stretch_button,
)
from components.metric_cards import kpi_row
from components.tables import evidence_table, html_table
from esg_data import AnalysisView, dict_items, fmt_size, safe_dict, safe_list
from ui_config import ALLOWED_EXTENSIONS, EXAMPLE_QUESTIONS, UPLOAD_DIR
from ui_state import (
    clear_queue, remove_staged, set_question, stage_uploads,
)

METHOD_LABELS = {
    "deterministic_tabular_extraction": "Deterministic table extraction",
    "llm_fallback": "Local LLM synthesis (llama3.2:3b)",
    "none": "No answer generated",
}


# --------------------------------------------------------------------------
# Backend actions
# --------------------------------------------------------------------------

def _save_staged_documents() -> tuple[list[str], dict]:
    """Write queued files to data/uploads with unique names (as before)."""
    UPLOAD_DIR.mkdir(parents=True, exist_ok=True)
    paths, mapping = [], {}
    for item in st.session_state["staged_files"]:
        ext = Path(item["name"]).suffix.lower()
        if ext not in ALLOWED_EXTENSIONS:
            continue
        saved = f"{Path(item['name']).stem}_{uuid.uuid4().hex[:8]}{ext}"
        destination = UPLOAD_DIR / saved
        with open(destination, "wb") as handle:
            handle.write(item["data"])
        paths.append(str(destination))
        mapping[item["uid"]] = saved
    return paths, mapping


def _run_analysis(question: str) -> None:
    st.session_state["run_error"] = None
    started = time.time()
    try:
        with st.status("Running the ESG multi-agent workflow…", expanded=True) as status:
            st.write("Saving queued documents")
            paths, mapping = _save_staged_documents()
            if not paths:
                raise ValueError("No valid documents were saved.")
            st.write(
                f"Executing workflow on {len(paths)} document(s) — extraction, mapping, "
                "evidence, conflicts, calculations, RAG, verification, compliance, report. "
                "Local models can take a few minutes."
            )
            output = backend_bridge.run_workflow(paths, question)
            status.update(label="Workflow finished", state="complete", expanded=False)
    except Exception as error:  # surfaced in the UI, never silently swallowed
        st.session_state["run_error"] = f"{type(error).__name__}: {error}"
        return

    st.session_state["uploaded_paths"] = paths
    st.session_state["workflow_result"] = output
    st.session_state["submitted_question"] = question
    st.session_state["run_documents"] = mapping
    st.session_state["last_run"] = {
        "finished_at": datetime.now().isoformat(timespec="seconds"),
        "seconds": time.time() - started,
    }

    entries = []
    if question:
        rag_results = safe_list(output.get("rag_results"))
        entries.append(
            {
                "question": question,
                "response": rag_results[0] if rag_results and isinstance(rag_results[0], dict) else None,
                "origin": "Analysis run",
                "asked_at": datetime.now().isoformat(timespec="seconds"),
            }
        )
    st.session_state["qa_entries"] = entries
    tone = "warning" if (output.get("errors") or "fail" in str(output.get("status", "")).lower()) else "success"
    st.session_state["flash"] = (
        tone,
        "ESG analysis finished with issues — review Agent Monitoring."
        if tone == "warning" else "ESG analysis completed successfully.",
    )
    st.rerun()


def _ask_followup(question: str) -> None:
    st.session_state["run_error"] = None
    try:
        with st.spinner("Searching indexed evidence…"):
            response = backend_bridge.ask_question(question)
    except Exception as error:
        st.session_state["run_error"] = f"Follow-up question failed: {error}"
        return
    st.session_state["qa_entries"].append(
        {
            "question": question,
            "response": response,
            "origin": "Follow-up",
            "asked_at": datetime.now().isoformat(timespec="seconds"),
        }
    )
    st.session_state["submitted_question"] = question
    st.rerun()


# --------------------------------------------------------------------------
# Upload + queue
# --------------------------------------------------------------------------

def _doc_status(view: AnalysisView, item: dict) -> tuple[str, str]:
    saved = st.session_state["run_documents"].get(item["uid"])
    if not view.has_result:
        return "Queued", "neutral"
    if saved is None:
        return "Queued · not yet analysed", "info"
    for result in view.extraction_results:
        if result.get("filename") == saved:
            count = result.get("total_evidence_records", 0)
            if count:
                return f"Analysed · {count} evidence", "success"
            return "Analysed · no structured evidence", "warning"
    return "Not processed — see errors", "danger"


def _upload_section(view: AnalysisView) -> None:
    with st.container(border=True):
        panel_header(
            "Document workspace",
            "Drag and drop ESG reports, workbooks and policy documents. Files stay queued "
            "while you move between pages.",
            "PDF · DOCX · XLSX · XLSM",
        )
        left, right = st.columns([1, 1.15], gap="large")
        with left:
            uploaded = st.file_uploader(
                "Upload ESG documents",
                type=[ext.lstrip(".") for ext in ALLOWED_EXTENSIONS],
                accept_multiple_files=True,
                key=f"doc_uploader_{st.session_state['uploader_nonce']}",
                label_visibility="collapsed",
            )
            if uploaded:
                stage_uploads(uploaded)
                st.session_state["uploader_nonce"] += 1
                st.rerun()
            st.caption("Scanned PDFs are processed with OCR (Tesseract) when no text layer exists.")
        with right:
            staged = st.session_state["staged_files"]
            if not staged:
                empty_state("No documents queued",
                            "Dropped files appear here, ready for analysis.",
                            "upload", compact=True)
                return
            head_l, head_r = st.columns([3, 1])
            head_l.markdown(f"**{len(staged)} document(s) queued**")
            with head_r:
                stretch_button("Clear queue", key="docs_clear_queue", on_click=clear_queue)
            for item in staged:
                label, tone = _doc_status(view, item)
                ext = Path(item["name"]).suffix.lstrip(".").upper()
                row, btn = st.columns([5, 1.6], vertical_alignment="center")
                with row:
                    render_html(
                        f'<div class="it-file"><div class="it-file-icon">{icon("file", 17)}</div>'
                        f'<div class="it-file-main"><div class="it-file-name">{esc(item["name"])}</div>'
                        f'<div class="it-file-meta">{esc(ext)} · {esc(fmt_size(item["size"]))}</div></div>'
                        f'{badge(label, tone)}</div>'
                    )
                with btn:
                    stretch_button("Remove", key=f"docs_remove_{item['uid']}",
                                   on_click=remove_staged, args=(item["uid"],),
                                   icon=":material/close:")


# --------------------------------------------------------------------------
# Q&A hero
# --------------------------------------------------------------------------

def _qa_section(view: AnalysisView) -> None:
    if "question_input" not in st.session_state:
        st.session_state["question_input"] = st.session_state["question_draft"]

    with st.container(border=True, key="qa_hero"):
        render_html(
            f'<div class="it-qa-head"><div class="it-qa-icon">{icon("message", 22)}</div>'
            '<div class="it-qa-title">Ask your ESG documents</div></div>'
            '<div class="it-qa-sub">Natural-language questions answered only from retrieved document '
            "evidence. If nothing relevant is found, Impactree says so instead of guessing.</div>"
        )
        question = st.text_area(
            "Your question",
            key="question_input",
            placeholder="e.g. What was the electricity consumption in FY2025?",
            height=92,
            label_visibility="collapsed",
        )
        st.session_state["question_draft"] = question
        question = question.strip()

        chip_cols = st.columns(len(EXAMPLE_QUESTIONS), gap="small")
        for index, (col, example) in enumerate(zip(chip_cols, EXAMPLE_QUESTIONS)):
            with col:
                stretch_button(example, key=f"qa_example_{index}",
                               on_click=set_question, args=(example,))

        st.write("")
        run_col, ask_col, hint_col = st.columns([1.1, 1.1, 1.6], vertical_alignment="center")
        with run_col:
            run_clicked = stretch_button(
                "Run ESG Analysis", key="docs_run_analysis", type="primary",
                icon=":material/play_arrow:",
                disabled=not st.session_state["staged_files"] or not backend_bridge.workflow_available(),
            )
        can_follow_up = (
            view.has_indexed_documents and backend_bridge.followup_available() and bool(question)
        )
        with ask_col:
            ask_clicked = stretch_button(
                "Ask follow-up", key="docs_ask_followup",
                icon=":material/chat:", disabled=not can_follow_up,
            )
        with hint_col:
            if not st.session_state["staged_files"] and not view.has_result:
                st.caption("Queue at least one document to run the analysis.")
            elif not view.has_result:
                st.caption("A question entered here is answered during the analysis run.")
            elif not view.has_indexed_documents:
                st.caption("Follow-up questions need successfully indexed documents.")
            else:
                st.caption("Documents are indexed — ask as many follow-up questions as you like.")

    if backend_bridge.WORKFLOW_IMPORT_ERROR:
        banner("danger", "Backend workflow could not be imported",
               backend_bridge.WORKFLOW_IMPORT_ERROR)
    if st.session_state.get("run_error"):
        banner("danger", "Request failed", st.session_state["run_error"])

    if run_clicked:
        _run_analysis(question)
    elif ask_clicked:
        _ask_followup(question)


# --------------------------------------------------------------------------
# Answers
# --------------------------------------------------------------------------

def _location_of(item: dict) -> str:
    meta = safe_dict(item.get("metadata"))
    name = meta.get("filename", "Unknown source")
    if meta.get("page_number") is not None:
        loc = f"Page {meta['page_number']}"
    elif meta.get("table_number") is not None and meta.get("row_number") is not None:
        loc = f"Table {meta['table_number']}, Row {meta['row_number']}"
    elif meta.get("paragraph_number") is not None:
        loc = f"Paragraph {meta['paragraph_number']}"
    elif meta.get("sheet_name") is not None and meta.get("row_number") is not None:
        loc = f"Sheet {meta['sheet_name']}, Row {meta['row_number']}"
    else:
        loc = meta.get("source_location", "Location unavailable")
    return f"{name} — {loc}"


def _render_passages(response: dict) -> None:
    passages = dict_items(response.get("retrieved_evidence"))
    if not passages:
        return
    with st.expander(f"Retrieved evidence passages ({len(passages)})"):
        for item in passages:
            text = item.get("text", item.get("document", "")) or ""
            snippet = " ".join(str(text).split())
            snippet = snippet if len(snippet) <= 700 else snippet[:699] + "…"
            score = ""
            for key in ("distance", "score"):
                if isinstance(item.get(key), (int, float)):
                    score = f" · {key} {item[key]:.3f}"
                    break
            render_html(
                f'<div class="it-passage"><div class="it-passage-ref">{esc(_location_of(item))}{esc(score)}</div>'
                f'<div class="it-passage-text">{esc(snippet)}</div></div>'
            )


def _render_answer(entry: dict, index: int) -> None:
    response = entry.get("response")
    response = response if isinstance(response, dict) else None
    status = (response or {}).get("status")
    key_kind = "ok" if status == "success" else "none" if status == "no_evidence" else "warn"

    with st.container(border=True, key=f"answer_{key_kind}_{index}"):
        if status == "success":
            state_badge = badge("Answered from evidence", "success")
        elif status == "no_evidence":
            state_badge = badge("No supporting evidence found", "warning")
        else:
            state_badge = badge("No answer produced", "neutral")
        method = METHOD_LABELS.get((response or {}).get("answer_method"), None)
        method_badge = badge(method, "info") if method and status == "success" else ""
        render_html(
            f'<div class="it-answer-label">{esc(entry.get("origin", "Question"))}</div>'
            f'<div class="it-answer-q">{esc(entry.get("question", ""))}</div>'
            f'<div style="display:flex;gap:8px;flex-wrap:wrap;margin-bottom:6px">{state_badge}{method_badge}</div>'
        )

        if response is None:
            st.warning(
                "No RAG answer was generated for this question. Check that documents were "
                "indexed and that Ollama is running (see Agent Monitoring)."
            )
            return

        answer_text = str(response.get("answer", "No answer available."))
        if status == "success":
            st.markdown(answer_text)
            if response.get("answer_method") == "llm_fallback":
                st.caption("Narrative answers are generated by a local language model — verify against the cited sources.")
        elif status == "no_evidence":
            st.markdown(answer_text)
            st.caption("Impactree abstained rather than guess. Try rephrasing, or confirm the "
                       "information exists in the uploaded documents.")
        else:
            st.warning(answer_text)

        sources = [s for s in safe_list(response.get("sources")) if s]
        references = [r for r in safe_list(response.get("source_references")) if r]
        if sources:
            render_html('<div class="it-answer-label">Source documents</div>' + "".join(
                f'<span class="it-source-chip">{icon("file", 13)}{esc(s)}</span>' for s in sources))
        if references:
            render_html('<div class="it-answer-label">Evidence lineage</div>' + "".join(
                f'<div class="it-ref">{icon("link", 14)}<span>{esc(r)}</span></div>' for r in references))
        _render_passages(response)


def _answers_section(view: AnalysisView) -> None:
    section_title("Answers")
    entries = st.session_state["qa_entries"]
    if not entries:
        empty_state(
            "No questions asked yet",
            "Ask a question above. Answers appear here with their source documents and "
            "evidence lineage." if view.has_result else
            "Run an analysis first — answers appear here with source documents and evidence lineage.",
            "message", compact=True,
        )
        return
    for position, entry in enumerate(reversed(entries)):
        _render_answer(entry, len(entries) - 1 - position)


# --------------------------------------------------------------------------
# Results tabs
# --------------------------------------------------------------------------

def _classification_summary(view: AnalysisView, saved_name: str) -> str:
    categories = safe_dict(safe_dict(view.classification.get(saved_name)).get("categories"))
    parts = [f"{k} {int(v) if float(v).is_integer() else v}" for k, v in categories.items()
             if isinstance(v, (int, float)) and not isinstance(v, bool)]
    return " · ".join(parts) if parts else "—"


def _results_section(view: AnalysisView) -> None:
    section_title("Analysis results")
    if not view.has_result:
        empty_state("No results yet", "Run the analysis to see processed documents, "
                    "extracted evidence and lineage.", "database")
        return

    kpi_row([
        dict(label="Documents processed", value=view.documents_processed, icon_name="file", tone="blue"),
        dict(label="Evidence records", value=len(view.evidence_records), icon_name="database", tone="green"),
        dict(label="Indexed chunks (RAG)", value=view.indexed_chunk_count, icon_name="layers", tone="violet"),
        dict(label="Workflow issues", value=len(view.errors), icon_name="alert",
             tone="amber" if view.errors else "slate"),
    ])
    st.write("")

    tab_docs, tab_evidence, tab_lineage = st.tabs(
        ["Processed documents", "Extracted evidence", "Source lineage"]
    )

    with tab_docs:
        name_by_saved = {}
        for item in st.session_state["staged_files"]:
            saved = st.session_state["run_documents"].get(item["uid"])
            if saved:
                name_by_saved[saved] = item["name"]
        rows = []
        for result in view.extraction_results:
            saved = str(result.get("filename", "Unknown"))
            rows.append({
                "Document": name_by_saved.get(saved, saved),
                "Evidence records": result.get("total_evidence_records", 0),
                "Extraction status": str(result.get("status") or "—"),
                "ESG classification signals": _classification_summary(view, saved),
            })
        if rows:
            html_table(["Document", "Evidence records", "Extraction status", "ESG classification signals"],
                       rows, status_columns=("Extraction status",))
        else:
            empty_state("No documents were processed", "The workflow returned no extraction results.",
                        "file", compact=True)
        if view.errors:
            st.write("")
            for message in view.errors:
                st.warning(message)

    with tab_evidence:
        if not view.rows:
            empty_state("No evidence extracted",
                        "No numeric ESG evidence was extracted from the uploaded documents.",
                        "database")
        else:
            f1, f2 = st.columns(2)
            pillars = f1.multiselect("Filter by pillar", sorted({r["Pillar"] for r in view.rows}),
                                     key="docs_filter_pillar", placeholder="All pillars")
            sources = f2.multiselect("Filter by source", sorted({r["Source"] for r in view.rows}),
                                     key="docs_filter_source", placeholder="All sources")
            filtered = [r for r in view.rows
                        if (not pillars or r["Pillar"] in pillars)
                        and (not sources or r["Source"] in sources)]
            st.caption(f"Showing {len(filtered)} of {len(view.rows)} evidence records.")
            evidence_table(filtered, height=420)

    with tab_lineage:
        if not view.rows:
            empty_state("No lineage to show", "Lineage is available once evidence is extracted.", "link")
        else:
            by_source: dict[str, list[dict]] = {}
            for row in view.rows:
                by_source.setdefault(row["Source"], []).append(row)
            st.caption("Each value is traced to the document and location it was extracted from.")
            for source, rows in by_source.items():
                with st.expander(f"{source} — {len(rows)} record(s)"):
                    html_table(["Metric", "Value", "Unit", "Period", "Location"], rows)


def render(view: AnalysisView) -> None:
    _upload_section(view)
    st.write("")
    _qa_section(view)
    _answers_section(view)
    _results_section(view)
