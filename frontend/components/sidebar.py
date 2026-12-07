"""Navy sidebar: brand, navigation, session card and platform facts."""

from __future__ import annotations

import streamlit as st

from components.common import esc, icon, render_html, stretch_button
from esg_data import AnalysisView
from ui_config import APP_NAME, APP_TAGLINE, PAGES, PLATFORM_FACTS
from ui_state import clear_results


def render_sidebar(view: AnalysisView) -> str:
    with st.sidebar:
        render_html(
            f'<div class="it-brand"><div class="it-brand-mark">{icon("leaf", 22)}</div>'
            f'<div><div class="it-brand-name">{esc(APP_NAME)}</div>'
            f'<div class="it-brand-sub">{esc(APP_TAGLINE)}</div></div></div>'
        )

        render_html('<div class="it-side-label">Workspace</div>')
        page_id = st.radio(
            "Navigation",
            options=list(PAGES.keys()),
            format_func=lambda pid: PAGES[pid][0],
            key="nav_page",
            label_visibility="collapsed",
        )

        render_html('<div class="it-side-label">Session</div>')
        staged = len(st.session_state.get("staged_files", []))
        dot = "it-dot-on" if view.has_result else "it-dot-off"
        state_text = "Analysis loaded" if view.has_result else "No analysis yet"
        last_run = st.session_state.get("last_run") or {}
        rows = [("Queued documents", staged)]
        if view.has_result:
            rows += [
                ("Processed", view.documents_processed),
                ("Evidence records", len(view.evidence_records)),
            ]
            if last_run.get("seconds") is not None:
                rows.append(("Last run", f"{last_run['seconds']:.0f}s"))
        row_html = "".join(
            f'<div class="it-side-row"><span>{esc(k)}</span><span>{esc(v)}</span></div>'
            for k, v in rows
        )
        render_html(
            f'<div class="it-side-card"><div class="it-side-row" style="padding-bottom:8px">'
            f'<span><span class="it-dot {dot}"></span>{esc(state_text)}</span><span></span></div>'
            f"{row_html}</div>"
        )
        stretch_button(
            "Clear current results",
            key="sidebar_clear_results",
            on_click=clear_results,
            disabled=not view.has_result,
        )

        render_html('<div class="it-side-label">Platform</div>')
        facts = "".join(
            f'<div class="it-side-row"><span>{esc(k)}</span><span>{esc(v)}</span></div>'
            for k, v in PLATFORM_FACTS
        )
        render_html(f'<div class="it-side-card">{facts}</div>')
    return page_id
