"""Session-state initialisation and small state helpers."""

from __future__ import annotations

import copy
import uuid
from pathlib import Path

import streamlit as st

from ui_config import ALLOWED_EXTENSIONS, DEFAULT_PAGE

DEFAULTS = {
    # Preserved from the original app.
    "workflow_result": None,
    "uploaded_paths": [],
    "submitted_question": "",
    # New.
    "nav_page": DEFAULT_PAGE,
    "staged_files": [],       # [{uid, name, size, data}]
    "uploader_nonce": 0,      # bump to reset the file_uploader widget
    "question_draft": "",     # survives page navigation
    "qa_entries": [],         # [{question, response, origin, asked_at}]
    "run_documents": {},      # staged uid -> saved filename of the last run
    "last_run": None,         # {finished_at, seconds, documents}
    "flash": None,            # (tone, message) shown once
    "run_error": None,
}


def init_state() -> None:
    for key, default in DEFAULTS.items():
        if key not in st.session_state:
            st.session_state[key] = copy.deepcopy(default)


def go_to(page_id: str) -> None:
    """Callback for navigation buttons (runs before the next rerun)."""
    st.session_state["nav_page"] = page_id


def clear_results() -> None:
    st.session_state["workflow_result"] = None
    st.session_state["uploaded_paths"] = []
    st.session_state["submitted_question"] = ""
    st.session_state["qa_entries"] = []
    st.session_state["run_documents"] = {}
    st.session_state["last_run"] = None
    st.session_state["run_error"] = None


def stage_uploads(files) -> int:
    """Add newly uploaded files to the persistent queue; return how many."""
    existing = {(f["name"], f["size"]) for f in st.session_state["staged_files"]}
    added = 0
    for uploaded in files or []:
        if Path(uploaded.name).suffix.lower() not in ALLOWED_EXTENSIONS:
            continue
        key = (uploaded.name, uploaded.size)
        if key in existing:
            continue
        st.session_state["staged_files"].append(
            {
                "uid": uuid.uuid4().hex[:10],
                "name": uploaded.name,
                "size": uploaded.size,
                "data": uploaded.getvalue(),
            }
        )
        existing.add(key)
        added += 1
    return added


def remove_staged(uid: str) -> None:
    st.session_state["staged_files"] = [
        f for f in st.session_state["staged_files"] if f["uid"] != uid
    ]


def clear_queue() -> None:
    st.session_state["staged_files"] = []
    st.session_state["uploader_nonce"] += 1


def set_question(text: str) -> None:
    st.session_state["question_input"] = text
