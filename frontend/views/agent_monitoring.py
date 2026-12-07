"""Page 5 — Agent Monitoring.

Only components present in the workflow result are shown. The timeline is
built from ``plan`` (task statuses) joined with ``workflow_trace``.
"""

from __future__ import annotations

import streamlit as st

from components.common import (
    banner, empty_state, esc, icon, panel_header, render_html, section_title,
    status_badge,
)
from components.tables import html_table
from components.metric_cards import kpi_row, status_kpi
from esg_data import AnalysisView, humanize, parse_timestamp, status_tone, trace_rows

_TL_ICON = {"success": "check", "danger": "x", "warning": "alert", "info": "circle", "neutral": "circle"}


def _latest_trace_by_agent(trace: list[dict]) -> dict:
    latest = {}
    for event in trace:
        latest[str(event.get("agent"))] = event
    return latest


def _timeline(view: AnalysisView) -> None:
    latest = _latest_trace_by_agent(view.trace)
    items = ""
    for task in view.plan:
        name = str(task.get("agent", "Unknown"))
        status = task.get("status", "unknown")
        tone = status_tone(status)
        event = latest.get(name, {})
        stamp = parse_timestamp(event.get("timestamp"))
        meta = f"Completed at {stamp.strftime('%H:%M:%S')} UTC" if stamp and status == "completed" else ""
        message = event.get("message") or "No trace event recorded for this task."
        items += (
            f'<div class="it-tl-item it-tl-{tone}"><div class="it-tl-dot">{icon(_TL_ICON.get(tone, "circle"), 15)}</div>'
            f'<div class="it-tl-body"><div class="it-tl-title">{esc(name)}{status_badge(status)}</div>'
            f'<div class="it-tl-msg">{esc(message)}</div>'
            f'<div class="it-tl-meta">{esc(meta)}</div></div></div>'
        )
    render_html(f'<div class="it-timeline">{items}</div>')


def render(view: AnalysisView) -> None:
    if not view.has_result:
        empty_state(
            "No workflow execution to monitor",
            "Run an ESG analysis to see the execution plan, task statuses, trace and verification results.",
            "activity",
            cta_label="Go to Document Intelligence",
            cta_page="documents",
            cta_key="monitor_empty_cta",
        )
        return

    completed = sum(1 for t in view.plan if t.get("status") == "completed")
    failed = sum(1 for t in view.plan if status_tone(t.get("status")) == "danger")
    vsum = view.verification_summary

    cols = st.columns(4, gap="medium")
    with cols[0]:
        status_kpi("Workflow status", view.status, detail="Final state of the workflow", icon_name="activity")
    with cols[1]:
        kpi_row([dict(label="Tasks completed", value=f"{completed}/{len(view.plan)}",
                      sub=f"{failed} failed" if failed else "No failed tasks",
                      icon_name="check-circle", tone="green" if not failed else "red")])
    with cols[2]:
        status_kpi("Verification", view.verification.get("overall_status"),
                   detail=f"{vsum.get('total_passed', 0)} passed checks", icon_name="shield")
    with cols[3]:
        kpi_row([dict(label="Warnings / errors", value=f"{vsum.get('total_warnings', 0)} / {len(view.errors)}",
                      sub="Verification warnings · workflow errors", icon_name="alert",
                      tone="amber" if (vsum.get("total_warnings") or view.errors) else "slate")])

    st.write("")
    left, right = st.columns([1, 1.25], gap="medium")
    with left:
        with st.container(border=True):
            panel_header("Execution plan", "Task status from the workflow plan", "plan")
            if view.plan:
                _timeline(view)
            else:
                empty_state("No execution plan", "The workflow returned no plan.", "clock", compact=True)
    with right:
        with st.container(border=True):
            panel_header("Workflow trace", "Events in the order they were recorded", "workflow_trace")
            rows = trace_rows(view.trace)
            if rows:
                shown = [
                    {**{k: v for k, v in r.items() if not k.startswith("_")},
                     "Since previous (s)": "—" if r["Since previous (s)"] is None else r["Since previous (s)"]}
                    for r in rows
                ]
                html_table(["Agent", "Event", "Message", "Time (UTC)", "Since previous (s)"],
                           shown, status_columns=("Event",))
                st.caption("“Since previous” is the gap between consecutive trace timestamps — "
                           "an approximation of each step's duration.")
            else:
                banner("warning", "No trace events recorded",
                       "The execution plan on the left still shows task statuses.")

    section_title("Verification results")
    status = view.verification.get("overall_status")
    if not view.verification:
        empty_state("No verification results", "The verification step did not return results.", "shield")
    else:
        kpi_row([
            dict(label="Overall verification", value=humanize(status), icon_name="shield",
                 tone={"success": "green", "warning": "amber", "danger": "red"}.get(status_tone(status), "slate"),
                 small=True),
            dict(label="Passed checks", value=vsum.get("total_passed", 0), icon_name="check-circle", tone="green"),
            dict(label="Warnings", value=vsum.get("total_warnings", 0), icon_name="alert", tone="amber"),
            dict(label="Failed checks", value=vsum.get("total_failed", 0), icon_name="x",
                 tone="red" if vsum.get("total_failed") else "slate"),
        ])
        st.write("")
        failed_checks = view.verification.get("failed_checks") or []
        warnings = view.verification.get("warnings") or []
        passed = view.verification.get("passed") or []
        if failed_checks:
            with st.expander(f"Failed checks ({len(failed_checks)})", expanded=True):
                for message in failed_checks:
                    st.error(str(message))
        if warnings:
            with st.expander(f"Warnings ({len(warnings)})", expanded=True):
                for message in warnings:
                    st.warning(str(message))
        if passed:
            with st.expander(f"Passed checks ({len(passed)})"):
                for message in passed:
                    st.markdown(f"- {message}")

    section_title("Workflow errors")
    if view.errors:
        for message in view.errors:
            st.error(message)
    else:
        banner("success", "No workflow errors reported")
