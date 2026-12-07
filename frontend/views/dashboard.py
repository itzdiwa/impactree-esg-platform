"""Page 1 — Executive Dashboard."""

from __future__ import annotations

import streamlit as st

from components import charts
from components.common import empty_state, panel_header, section_title
from components.metric_cards import (
    completeness_ring, kpi_row, pillar_card, status_kpi,
)
from components.tables import evidence_table
from esg_data import PILLARS, AnalysisView


def render(view: AnalysisView) -> None:
    if not view.has_result:
        empty_state(
            "No analysis loaded yet",
            "Upload ESG documents in Document Intelligence and run the analysis "
            "workflow. This dashboard is populated only from the workflow result "
            "— nothing is shown until real values exist.",
            "layers",
            cta_label="Go to Document Intelligence",
            cta_page="documents",
            cta_key="dash_empty_cta",
        )
        return

    calc = view.calc_summary
    conflicts = view.conflict_summary
    comp = view.compliance_summary
    completeness = view.completeness_percent

    kpi_row(
        [
            dict(label="Documents processed", value=view.documents_processed,
                 sub=f"{len(view.extracted_documents)} extracted · {view.indexed_chunk_count} chunks indexed",
                 icon_name="file", tone="blue"),
            dict(label="Evidence records", value=len(view.evidence_records),
                 sub=f"{len({r['Metric'] for r in view.rows})} distinct metric(s)",
                 icon_name="database", tone="green"),
            dict(label="Successful calculations", value=calc.get("successful", 0),
                 sub=f"of {calc.get('total_calculations', 0)} attempted",
                 icon_name="check-circle", tone="green"),
            dict(label="Confirmed conflicts", value=conflicts.get("conflicts", 0),
                 sub=f"{conflicts.get('requires_review', 0)} comparison(s) need review",
                 icon_name="alert",
                 tone="red" if conflicts.get("conflicts", 0) else "slate"),
        ]
    )

    st.write("")
    c1, c2, c3 = st.columns([1.35, 1, 1], gap="medium")
    with c1:
        with st.container(border=True):
            panel_header("Disclosure completeness", "Configured expected metrics",
                         "compliance_results")
            completeness_ring(
                completeness,
                [
                    ("Expected metrics", comp.get("total_expected_metrics", "—")),
                    ("Disclosed", comp.get("disclosed_metrics", "—")),
                    ("Missing evidence", comp.get("missing_disclosures", "—")),
                    ("Manual review", comp.get("items_requiring_review", "—")),
                ],
            )
    with c2:
        status_kpi("Workflow status", view.status,
                   detail=f"{sum(1 for t in view.plan if t.get('status') == 'completed')} of "
                          f"{len(view.plan)} planned tasks completed",
                   icon_name="activity")
        st.write("")
        status_kpi("Verification status", view.verification.get("overall_status"),
                   detail=(
                       f"{view.verification_summary.get('total_passed', 0)} passed · "
                       f"{view.verification_summary.get('total_warnings', 0)} warnings · "
                       f"{view.verification_summary.get('total_failed', 0)} failed"
                   ),
                   icon_name="shield")
    with c3:
        with st.container(border=True):
            panel_header("Evidence conflicts", "Comparison outcomes", "conflict_results")
            bars = charts.counts_bar(
                [
                    ("Single source", conflicts.get("single_source"), "#94A3B8"),
                    ("Corroborated", conflicts.get("corroborated"), "#10B981"),
                    ("Conflicts", conflicts.get("conflicts"), "#DC2626"),
                    ("Review", conflicts.get("requires_review"), "#3E7BD1"),
                ],
                height=190,
            )
            if bars is None:
                empty_state("No comparison data", "Conflict detection returned no summary.",
                            "search", compact=True)
            else:
                charts.show(bars)

    section_title("Emissions and reporting-period comparison")
    left, right = st.columns([1.15, 1], gap="medium")
    with left:
        with st.container(border=True):
            panel_header("GHG emissions by reporting period",
                         "Scope 1 + Scope 2 (calculated, tCO2e)", "calculation_results")
            chart = charts.ghg_chart(view.calc_items)
            if chart is None:
                empty_state(
                    "No GHG totals available",
                    "Scope 1 and Scope 2 evidence was not available (or was ambiguous) "
                    "for a reporting period, so no total could be calculated.",
                    "activity", compact=True,
                )
            else:
                charts.show(chart)
    with right:
        with st.container(border=True):
            panel_header("Period-over-period change", "Calculated percentage changes",
                         "calculation_results")
            chart = charts.change_chart(view.calc_items)
            if chart is None:
                empty_state("No period changes calculated",
                            "A change needs unambiguous values in both reporting periods.",
                            "activity", compact=True)
            else:
                charts.show(chart)

    section_title("Environmental · Social · Governance indicators")
    cols = st.columns(3, gap="medium")
    for col, pillar in zip(cols, PILLARS):
        with col:
            pillar_card(pillar, view.rows_for(pillar), view.series_for(pillar))
    if view.rows and view.keyword_grouped_count:
        st.caption(
            "Evidence records carry no ESG category field, so metrics are grouped "
            "into pillars in the frontend by metric-name keywords (display grouping only)."
        )

    section_title("ESG performance by reporting period")
    with st.container(border=True):
        panel_header("Indicator values by period", "Extracted evidence (unambiguous values only)",
                     "evidence_records")
        shown = view.series[:6]
        chart, excluded = charts.metric_facets(shown, columns=3)
        if chart is None:
            empty_state("No numeric evidence to plot",
                        "No evidence record with a numeric value and reporting period was extracted.",
                        "database", compact=True)
        else:
            charts.show(chart)
            note = []
            if len(view.series) > len(shown):
                note.append(f"Showing {len(shown)} of {len(view.series)} metrics — see ESG Analytics for all.")
            if excluded:
                note.append(f"{excluded} metric/period point(s) with conflicting values are excluded.")
            if note:
                st.caption(" ".join(note))

    section_title("Recent evidence")
    with st.container(border=True):
        panel_header("Latest extracted evidence", "First 8 records", "evidence_records")
        if view.rows:
            evidence_table(view.rows[:8])
        else:
            empty_state("No evidence records", "No ESG evidence was extracted from the documents.",
                        "database", compact=True)
