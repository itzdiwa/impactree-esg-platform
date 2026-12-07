"""Page 4 — Compliance & Disclosure.

Three different things are kept visually and verbally distinct:
  * Missing evidence      — expected metric with no matching evidence found
  * Review required       — evidence exists but needs a human decision
  * Confirmed conflict    — sources disagree on the same metric and period
None of them is presented as legal non-compliance.
"""

from __future__ import annotations

import streamlit as st

from components import charts
from components.common import (
    banner, empty_state, esc, panel_header, render_html, section_title,
)
from components.metric_cards import completeness_ring
from components.tables import evidence_table, html_table, records_table
from esg_data import (
    AnalysisView, expected_metric_rows, item_name, safe_list,
)

DEFINITIONS = (
    ("Missing evidence", "warning",
     "An expected metric for which no matching evidence was found in the uploaded documents. "
     "It may exist elsewhere — absence here is an evidence gap, not a violation."),
    ("Manual review", "info",
     "Evidence exists but the automated check cannot settle it (for example, context, "
     "units or reporting boundaries). A person should decide."),
    ("Confirmed conflict", "danger",
     "Two or more sources report different values for the same metric, period and unit. "
     "No single value is selected automatically."),
)


def render(view: AnalysisView) -> None:
    if not view.has_result:
        empty_state(
            "No disclosure assessment yet",
            "Run an ESG analysis to compare extracted evidence against the configured "
            "list of expected metrics.",
            "shield",
            cta_label="Go to Document Intelligence",
            cta_page="documents",
            cta_key="compliance_empty_cta",
        )
        return

    compliance = view.compliance
    if compliance.get("status") == "failed" or (compliance.get("error") and not view.compliance_summary):
        banner("danger", "The disclosure assessment failed",
               str(compliance.get("error", "No details were returned.")))
        return
    if not compliance:
        empty_state("Compliance results unavailable",
                    "The workflow did not return a compliance assessment.", "shield")
        return

    summary = view.compliance_summary
    banner(
        "info",
        "How to read this page",
        "Disclosure completeness measures how many configured expected metrics were found in "
        "the uploaded documents. It is a project-defined evidence check — not a legal or "
        "regulatory compliance determination.",
    )

    top_left, top_right = st.columns([1, 1.5], gap="medium")
    with top_left:
        with st.container(border=True):
            panel_header("Disclosure completeness", None, "compliance_results")
            completeness_ring(
                view.completeness_percent,
                [("Expected metrics", summary.get("total_expected_metrics", "—")),
                 ("Disclosed", summary.get("disclosed_metrics", "—")),
                 ("Missing evidence", summary.get("missing_disclosures", "—")),
                 ("Manual review", summary.get("items_requiring_review", "—"))],
            )
    with top_right:
        with st.container(border=True):
            panel_header("Counts by outcome", "Independent counts (an item can appear in more than one)",
                         "compliance_results")
            chart = charts.counts_bar(
                [
                    ("Disclosed", summary.get("disclosed_metrics"), "#10B981"),
                    ("Missing evidence", summary.get("missing_disclosures"), "#D97706"),
                    ("Manual review", summary.get("items_requiring_review"), "#3E7BD1"),
                    ("Confirmed conflicts", view.conflict_summary.get("conflicts"), "#DC2626"),
                ],
                horizontal=True, height=190,
            )
            if chart is None:
                empty_state("No counts available", "The assessment returned no summary.", "pie", compact=True)
            else:
                charts.show(chart)

    section_title("Three different kinds of finding")
    cols = st.columns(3, gap="medium")
    for col, (title, tone, text) in zip(cols, DEFINITIONS):
        with col:
            render_html(
                f'<div class="it-banner it-banner-{tone}" style="height:100%"><div>'
                f"<b>{esc(title)}</b><span>{esc(text)}</span></div></div>"
            )

    section_title("Expected metrics")
    rows = expected_metric_rows(compliance)
    if rows:
        html_table(["Metric", "Status", "Detail"], rows, status_columns=("Status",))
    else:
        empty_state("No expected-metric list returned", "The assessment contained no items.", "shield", compact=True)

    st.write("")
    t_disc, t_missing, t_review, t_conflict, t_support = st.tabs(
        ["Disclosed", "Missing evidence", "Manual review", "Confirmed conflicts", "Supporting evidence"]
    )

    disclosed = safe_list(compliance.get("disclosed"))
    missing = safe_list(compliance.get("missing"))
    review = safe_list(compliance.get("review_required"))

    with t_disc:
        if disclosed:
            records_table(disclosed)
        else:
            empty_state("No disclosed metrics", "No expected metric was matched to evidence.", "inbox", compact=True)
    with t_missing:
        if missing:
            records_table(missing)
            st.caption("Missing evidence does not establish non-compliance.")
        else:
            banner("success", "No missing disclosures identified",
                   "Every configured expected metric had matching evidence.")
    with t_review:
        if review:
            records_table(review)
        else:
            banner("success", "No manual review items identified")
    with t_conflict:
        conflicts = view.confirmed_conflicts
        if conflicts:
            banner("danger", f"{len(conflicts)} confirmed conflict(s)",
                   "Sources disagree on the same metric and period. Resolve them against the source documents.")
            records_table(conflicts)
        else:
            banner("success", "No confirmed conflicts",
                   f"{view.conflict_summary.get('total_comparisons', 0)} evidence group(s) were compared.")
        pending = [c for c in view.review_comparisons if c.get("status") != "conflict"]
        if pending:
            st.markdown("**Other comparisons flagged for review**")
            records_table(pending)
    with t_support:
        names = {item_name(i).strip().lower() for i in disclosed}
        matched = [r for r in view.rows if r["Metric"].strip().lower() in names]
        if matched:
            st.caption("Evidence records whose metric name matches a disclosed item.")
            evidence_table(matched)
        elif view.rows:
            st.caption("No evidence metric name exactly matches a disclosed item name; "
                       "all extracted evidence is listed below.")
            evidence_table(view.rows)
        else:
            empty_state("No evidence records", "No evidence was extracted.", "database", compact=True)

    disclaimer = compliance.get("disclaimer")
    if disclaimer:
        st.caption(str(disclaimer))
