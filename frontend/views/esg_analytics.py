"""Page 3 — ESG Analytics (Environmental / Social / Governance)."""

from __future__ import annotations

import pandas as pd
import streamlit as st

from components import charts
from components.common import (
    empty_state, panel_header, section_title, stretch_dataframe,
)
from components.metric_cards import kpi_row, metric_card_grid, pillar_card
from components.tables import evidence_table, html_table
from esg_data import (
    PILLARS, AnalysisView, calc_period_label, describe_inputs, fmt_number, humanize,
)


def _calculation_rows(view: AnalysisView) -> list[dict]:
    rows = []
    for item in view.calc_items:
        rows.append(
            {
                "Metric": item.get("metric", item.get("name", "Unknown")),
                "Period": calc_period_label(item),
                "Value": fmt_number(item.get("value")),
                "Unit": item.get("unit") or "—",
                "Status": humanize(item.get("status")),
                "Interpretation": humanize(item.get("interpretation")) if item.get("interpretation") else "—",
                "Formula": item.get("formula") or "—",
            }
        )
    return rows


def _pillar_tab(view: AnalysisView, pillar: str) -> None:
    rows, series = view.rows_for(pillar), view.series_for(pillar)
    if not rows:
        empty_state(
            f"No {pillar.lower()} evidence extracted",
            f"None of the evidence records extracted from the uploaded documents "
            f"fall under {pillar.lower()} metrics. This reflects the supplied "
            f"documents and extraction coverage, not a finding about the organisation.",
            "inbox",
        )
        return

    section_title("Metric summary")
    metric_card_grid(series, columns=3)

    with st.container(border=True):
        panel_header("Reporting-period comparison", "Unambiguous extracted values", "evidence_records")
        chart, excluded = charts.metric_facets(series, pillar=pillar, columns=3)
        if chart is None:
            empty_state("Nothing to plot",
                        "Values are missing, non-numeric or conflicting for every metric here.",
                        "database", compact=True)
        else:
            charts.show(chart)
            if excluded:
                st.caption(f"{excluded} point(s) with conflicting values across sources are excluded from the chart.")

    if pillar == "Environmental":
        chart = charts.ghg_chart(view.calc_items)
        if chart is not None:
            with st.container(border=True):
                panel_header("Total Scope 1 & 2 emissions", "Calculated from unambiguous inputs",
                             "calculation_results")
                charts.show(chart)
    if pillar == "Social":
        chart = charts.workforce_chart(view.calc_items)
        if chart is not None:
            with st.container(border=True):
                panel_header("Women employee representation", "Calculated share of total employees",
                             "calculation_results")
                charts.show(chart)

    section_title("Evidence table")
    evidence_table(rows, drop=("Pillar",))


def render(view: AnalysisView) -> None:
    if not view.has_result:
        empty_state(
            "No analytics available",
            "Run an ESG analysis to see indicators, reporting-period comparisons and calculations.",
            "activity",
            cta_label="Go to Document Intelligence",
            cta_page="documents",
            cta_key="analytics_empty_cta",
        )
        return

    calc = view.calc_summary
    kpi_row(
        [
            dict(label="Total calculations", value=calc.get("total_calculations", 0),
                 icon_name="activity", tone="slate"),
            dict(label="Successful", value=calc.get("successful", 0),
                 icon_name="check-circle", tone="green"),
            dict(label="Incomplete / ambiguous", value=calc.get("incomplete_or_ambiguous", 0),
                 sub="Inputs missing or conflicting", icon_name="alert", tone="amber"),
            dict(label="Other issues", value=calc.get("other_issues", 0),
                 icon_name="alert", tone="red" if calc.get("other_issues", 0) else "slate"),
        ]
    )
    st.write("")

    tabs = st.tabs(["Overview", "Environmental", "Social", "Governance", "Calculations"])

    with tabs[0]:
        cols = st.columns(3, gap="medium")
        for col, pillar in zip(cols, PILLARS):
            with col:
                pillar_card(pillar, view.rows_for(pillar), view.series_for(pillar))
        if view.keyword_grouped_count:
            st.caption(
                "Evidence records carry no ESG category field, so metrics are grouped into "
                "pillars here by metric-name keywords. Document-level classification below "
                "comes from the backend ESG mapper."
            )
        st.write("")
        left, right = st.columns([1, 1], gap="medium")
        with left:
            with st.container(border=True):
                panel_header("Document ESG classification",
                             "Keyword-based signal counts (heuristic, not calibrated)",
                             "esg_classification")
                chart = charts.classification_chart(view.classification)
                if chart is None:
                    empty_state("No classification data", "The ESG mapper returned no category counts.",
                                "layers", compact=True)
                else:
                    charts.show(chart)
        with right:
            with st.container(border=True):
                panel_header("Period-over-period change", "Calculated percentage changes",
                             "calculation_results")
                chart = charts.change_chart(view.calc_items)
                if chart is None:
                    empty_state("No period changes calculated",
                                "A change needs unambiguous values in both periods.",
                                "activity", compact=True)
                else:
                    charts.show(chart)
                    st.caption("Direction only — a decrease or increase is not a judgement of performance.")

    with tabs[1]:
        _pillar_tab(view, "Environmental")
    with tabs[2]:
        _pillar_tab(view, "Social")
    with tabs[3]:
        _pillar_tab(view, "Governance")

    with tabs[4]:
        rows = _calculation_rows(view)
        if not rows:
            empty_state("No calculation details", "The calculation engine returned no items.",
                        "activity")
        else:
            html_table(
                ["Metric", "Period", "Value", "Unit", "Status", "Interpretation", "Formula"],
                rows,
                status_columns=("Status",),
            )
            section_title("Inputs and sources")
            st.caption("Every calculation is traceable to its input evidence.")
            for index, item in enumerate(view.calc_items):
                title = f"{item.get('metric', 'Calculation')} · {calc_period_label(item)}"
                with st.expander(title, expanded=False):
                    inputs = describe_inputs(item.get("inputs"))
                    if inputs:
                        stretch_dataframe(pd.DataFrame(inputs))
                    else:
                        st.caption("No input details were returned for this calculation.")
