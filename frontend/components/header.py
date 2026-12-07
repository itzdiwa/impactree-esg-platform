"""Page header, run-status pills and one-shot banners."""

from __future__ import annotations

import streamlit as st

from components.common import badge, banner, esc, render_html, status_badge
from esg_data import AnalysisView, humanize
from ui_config import PAGES


def render_header(page_id: str, view: AnalysisView) -> None:
    _, title, subtitle = PAGES[page_id]
    pills = ""
    if view.has_result:
        pills += status_badge(view.status, f"Workflow · {humanize(view.status)}")
        pills += badge(f"{view.documents_processed} document(s)", "neutral")
        pills += badge("Live workflow result", "success")
    else:
        pills += badge("No analysis loaded", "neutral")
    render_html(
        f'<div class="it-header"><div><h1 class="it-title">{esc(title)}</h1>'
        f'<div class="it-subtitle">{esc(subtitle)}</div></div>'
        f'<div class="it-header-pills">{pills}</div></div>'
    )

    flash = st.session_state.get("flash")
    if flash:
        tone, message = flash
        banner(tone, message)
        st.session_state["flash"] = None

    if view.has_result and (view.workflow_failed or view.errors):
        tone = "danger" if view.workflow_failed else "warning"
        title_text = (
            "The workflow reported a failure"
            if view.workflow_failed
            else f"The workflow completed with {len(view.errors)} issue(s)"
        )
        detail = view.errors[0] if view.errors else f"Status: {humanize(view.status)}"
        banner(tone, title_text, f"{detail} — see Agent Monitoring for the full trace.")
