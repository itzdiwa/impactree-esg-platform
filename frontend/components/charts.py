"""Altair charts. Every chart is built from backend values only; each
function returns ``None`` when there is nothing real to plot so the caller
can show an empty state instead of a fabricated chart."""

from __future__ import annotations

import inspect

import altair as alt
import pandas as pd
import streamlit as st

from components.common import _stretch_call
from esg_data import (
    PILLARS,
    WOMEN_REPRESENTATION_METRIC,
    change_records,
    classification_records,
    ghg_breakdown,
    percentage_records,
    period_sort_key,
    series_chart_records,
)
from ui_config import PILLAR_COLORS

INK, MUTED, GRID = "#0F172A", "#64748B", "#E8ECF2"
EMERALD = "#10B981"
FONT = "Inter, Segoe UI, system-ui, sans-serif"

_ALT_KWARGS = (
    {"theme": None}
    if "theme" in inspect.signature(st.altair_chart).parameters
    else {}
)


def _finish(chart, height: int | None = None):
    if height is not None:
        chart = chart.properties(height=height)
    return (
        chart.configure_view(strokeWidth=0)
        .configure_axis(
            labelColor=MUTED, titleColor="#475569", gridColor=GRID,
            domainColor="#CBD5E1", tickColor="#CBD5E1",
            labelFont=FONT, titleFont=FONT, labelFontSize=11, titleFontSize=11,
        )
        .configure_legend(labelColor="#334155", labelFont=FONT, titleFont=FONT, symbolType="square")
        .configure_header(labelFont=FONT, labelColor=INK)
    )


def show(chart) -> None:
    """Render an Altair chart full-width with the Impactree styling."""
    _stretch_call(st.altair_chart, chart, **_ALT_KWARGS)


# --------------------------------------------------------------------------

def ghg_chart(calc_items: list[dict]):
    components, totals, unit = ghg_breakdown(calc_items)
    if not totals:
        return None
    order = sorted({t["Period"] for t in totals}, key=period_sort_key)
    total_df = pd.DataFrame(totals)
    total_df["Label"] = total_df["Total"].map(lambda v: f"{v:,.2f}".rstrip("0").rstrip("."))

    x = alt.X("Period:N", sort=order, title=None, axis=alt.Axis(labelAngle=0))
    if components:
        bars = alt.Chart(pd.DataFrame(components)).mark_bar(size=54).encode(
            x=x,
            y=alt.Y("Value:Q", title=unit, stack="zero"),
            color=alt.Color(
                "Component:N",
                scale=alt.Scale(domain=["Scope 1", "Scope 2"], range=["#0F766E", "#5EEAD4"]),
                legend=alt.Legend(orient="bottom", title=None),
            ),
            tooltip=["Period", "Component", alt.Tooltip("Value:Q", format=",.2f")],
        )
    else:
        bars = alt.Chart(total_df).mark_bar(size=54, color=EMERALD).encode(
            x=x, y=alt.Y("Total:Q", title=unit),
            tooltip=["Period", alt.Tooltip("Total:Q", format=",.2f")],
        )
    labels = alt.Chart(total_df).mark_text(dy=-8, fontWeight=600, color=INK, fontSize=12).encode(
        x=x, y=alt.Y("Total:Q"), text="Label:N",
    )
    return _finish(alt.layer(bars, labels), 300)


def change_chart(calc_items: list[dict]):
    records = change_records(calc_items)
    if not records:
        return None
    df = pd.DataFrame(records)
    lo, hi = min(0.0, df["Value"].min()), max(0.0, df["Value"].max())
    pad = max((hi - lo) * 0.3, 1.0)
    domain = [lo - (pad if lo < 0 else 0), hi + (pad if hi > 0 else 0)]
    base = alt.Chart(df)
    bars = base.mark_bar(size=22, cornerRadiusEnd=3).encode(
        y=alt.Y("Label:N", sort=None, title=None, axis=alt.Axis(labelLimit=230)),
        x=alt.X("Value:Q", title="Change vs previous period (%)",
                scale=alt.Scale(domain=domain)),
        color=alt.Color(
            "Direction:N",
            scale=alt.Scale(
                domain=["Decrease", "Increase", "No change"],
                range=["#0F766E", "#D97706", "#94A3B8"],
            ),
            legend=alt.Legend(orient="bottom", title=None),
        ),
        tooltip=["Label", "Periods", alt.Tooltip("Value:Q", format=".2f")],
    )
    def _labels(condition, align, dx):
        return (
            base.transform_filter(condition)
            .mark_text(align=align, dx=dx, fontWeight=600, color=INK, fontSize=12)
            .encode(y=alt.Y("Label:N", sort=None), x="Value:Q",
                    text=alt.Text("Value:Q", format="+.2f"))
        )

    labels = alt.layer(
        _labels(alt.datum.Value < 0, "right", -6),
        _labels(alt.datum.Value >= 0, "left", 6),
    )
    rule = alt.Chart(pd.DataFrame({"z": [0]})).mark_rule(color="#94A3B8").encode(x="z:Q")
    return _finish(alt.layer(bars, labels, rule), 40 * len(records) + 70)


def workforce_chart(calc_items: list[dict]):
    records = percentage_records(calc_items, WOMEN_REPRESENTATION_METRIC)
    if not records:
        return None
    df = pd.DataFrame(records)
    order = list(df["Period"])
    base = alt.Chart(df)
    bars = base.mark_bar(size=54, color="#3E7BD1", cornerRadiusTopLeft=4, cornerRadiusTopRight=4).encode(
        x=alt.X("Period:N", sort=order, title=None, axis=alt.Axis(labelAngle=0)),
        y=alt.Y("Value:Q", title="% of total employees", scale=alt.Scale(domain=[0, 100])),
        tooltip=["Period", alt.Tooltip("Value:Q", format=".2f")],
    )
    labels = base.mark_text(dy=-8, fontWeight=600, color=INK, fontSize=12).encode(
        x=alt.X("Period:N", sort=order), y="Value:Q",
        text=alt.Text("Value:Q", format=".2f"),
    )
    return _finish(alt.layer(bars, labels), 260)


def metric_facets(series_list, pillar: str | None = None, columns: int = 3):
    """Small multiples of metric values by reporting period.

    Only unambiguous values are plotted. Returns ``(chart, excluded_count)``.
    """
    records, excluded = series_chart_records(series_list)
    if not records:
        return None, excluded
    df = pd.DataFrame(records)
    periods = sorted(df["Period"].unique(), key=period_sort_key)
    color = PILLAR_COLORS.get(pillar or "", EMERALD)
    base = alt.Chart(df).encode(
        x=alt.X("Period:N", sort=periods, title=None, axis=alt.Axis(labelAngle=0)),
        y=alt.Y("Value:Q", title=None),
    )
    bars = base.mark_bar(size=34, color=color, cornerRadiusTopLeft=3, cornerRadiusTopRight=3).encode(
        tooltip=["Metric", "Period", alt.Tooltip("Value:Q", format=",.2f")],
    )
    labels = base.mark_text(dy=-7, fontSize=11, fontWeight=600, color=INK).encode(
        text=alt.Text("Value:Q", format=",.2~f"),
    )
    layered = alt.layer(bars, labels).properties(width=190, height=150)
    n_metrics = df["Metric"].nunique()
    chart = layered.facet(
        facet=alt.Facet(
            "Metric:N", title=None,
            header=alt.Header(labelFontWeight=600, labelFontSize=11, labelLimit=230, labelAnchor="start"),
        ),
        columns=min(columns, max(n_metrics, 1)),
    ).resolve_scale(y="independent")
    return _finish(chart), excluded


def classification_chart(classification: dict):
    records = classification_records(classification)
    if not records:
        return None
    df = pd.DataFrame(records)
    domain = list(PILLARS) + ["Unclassified"]
    present = [d for d in domain if d in set(df["Category"])]
    extra = [c for c in df["Category"].unique() if c not in domain]
    domain_all = present + extra
    colors = [PILLAR_COLORS.get(d, "#CBD5E1") for d in domain_all]
    chart = alt.Chart(df).mark_bar(size=26).encode(
        y=alt.Y("Document:N", title=None, axis=alt.Axis(labelLimit=260)),
        x=alt.X("Count:Q", title="Classification signals", stack="zero"),
        color=alt.Color(
            "Category:N",
            scale=alt.Scale(domain=domain_all, range=colors),
            legend=alt.Legend(orient="bottom", title=None),
        ),
        tooltip=["Document", "Category", alt.Tooltip("Count:Q", format=",.0f")],
    )
    return _finish(chart, max(90, 46 * df["Document"].nunique() + 60))


def counts_bar(items: list[tuple[str, float, str]], *, horizontal: bool = False, height: int = 220):
    """Simple labelled bar chart for already-computed backend counts."""
    items = [(k, v, c) for k, v, c in items if v is not None]
    if not items:
        return None
    df = pd.DataFrame(items, columns=["Category", "Count", "Color"])
    order = list(df["Category"])
    base = alt.Chart(df)
    color = alt.Color(
        "Category:N", scale=alt.Scale(domain=order, range=list(df["Color"])), legend=None
    )
    if horizontal:
        bars = base.mark_bar(size=22, cornerRadiusEnd=3).encode(
            y=alt.Y("Category:N", sort=order, title=None),
            x=alt.X("Count:Q", title=None, axis=alt.Axis(tickMinStep=1)),
            color=color, tooltip=["Category", "Count"],
        )
        labels = base.mark_text(align="left", dx=5, fontWeight=600, color=INK).encode(
            y=alt.Y("Category:N", sort=order), x="Count:Q", text=alt.Text("Count:Q", format=".0f"),
        )
    else:
        bars = base.mark_bar(size=44, cornerRadiusTopLeft=4, cornerRadiusTopRight=4).encode(
            x=alt.X("Category:N", sort=order, title=None, axis=alt.Axis(labelAngle=0)),
            y=alt.Y("Count:Q", title=None, axis=alt.Axis(tickMinStep=1)),
            color=color, tooltip=["Category", "Count"],
        )
        labels = base.mark_text(dy=-8, fontWeight=600, color=INK).encode(
            x=alt.X("Category:N", sort=order), y="Count:Q", text=alt.Text("Count:Q", format=".0f"),
        )
    return _finish(alt.layer(bars, labels), height)
