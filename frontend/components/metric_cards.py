"""KPI, status, ring, pillar and metric cards."""

from __future__ import annotations

import streamlit as st

from components.common import PILLAR_ICON, esc, icon, render_html, status_badge
from esg_data import MetricSeries, fmt_number, humanize, status_tone
from ui_config import PILLAR_COLORS

_TONE_FROM_STATUS = {
    "success": "green", "warning": "amber", "danger": "red",
    "info": "blue", "neutral": "slate",
}


def kpi_card(label, value, *, sub=None, icon_name="activity", tone="green", small=False) -> None:
    value_cls = "it-kpi-value it-kpi-value-sm" if small else "it-kpi-value"
    render_html(
        f'<div class="it-kpi it-tone-{tone}">'
        f'<div class="it-kpi-top"><span class="it-kpi-label">{esc(label)}</span>'
        f'<span class="it-kpi-icon">{icon(icon_name, 17)}</span></div>'
        f'<div class="{value_cls}">{esc(value)}</div>'
        f'<div class="it-kpi-sub">{esc(sub) if sub else "&nbsp;"}</div></div>'
    )


def kpi_row(items: list[dict]) -> None:
    columns = st.columns(len(items), gap="medium")
    for column, item in zip(columns, items):
        with column:
            kpi_card(**item)


def status_kpi(label: str, status, *, detail: str = "", icon_name="activity") -> None:
    tone = _TONE_FROM_STATUS.get(status_tone(status), "slate")
    text = humanize(status) if status else "Not available"
    render_html(
        f'<div class="it-kpi it-tone-{tone}">'
        f'<div class="it-kpi-top"><span class="it-kpi-label">{esc(label)}</span>'
        f'<span class="it-kpi-icon">{icon(icon_name, 17)}</span></div>'
        f'<div class="it-kpi-value it-kpi-value-sm">{esc(text)}</div>'
        f'<div class="it-kpi-sub">{esc(detail) if detail else "&nbsp;"}</div></div>'
    )


def completeness_ring(percent, rows: list[tuple[str, object]]) -> None:
    """Ring driven by the backend's ``disclosure_completeness_percent``."""
    if percent is None:
        ring = '<div class="it-ring" style="--p:0"><div class="it-ring-inner"><b>—</b></div></div>'
    else:
        ring = (
            f'<div class="it-ring" style="--p:{percent:.1f}"><div class="it-ring-inner">'
            f"<b>{percent:g}%</b></div></div>"
        )
    stats = "".join(
        f'<div class="it-stat-row"><span>{esc(k)}</span><b>{esc(v)}</b></div>'
        for k, v in rows
    )
    render_html(f'<div class="it-ring-wrap">{ring}<div class="it-stat-list">{stats}</div></div>')


def pillar_card(pillar: str, rows: list[dict], series: list[MetricSeries]) -> None:
    color = PILLAR_COLORS.get(pillar, "#94A3B8")
    periods = sorted({r["Period"] for r in rows if r["Period"] != "—"})
    meta = (
        f"{len(series)} metric(s) · periods: {', '.join(periods)}"
        if rows else "No evidence extracted for this pillar"
    )
    items = ""
    for s in series[:4]:
        latest = s.periods[-1] if s.periods else None
        if latest is None:
            continue
        values = s.values[latest]
        shown = (
            fmt_number(values[0])
            if len(values) == 1
            else " / ".join(fmt_number(v) for v in values) + " (conflicting)"
        )
        unit = f"&nbsp;{esc(s.unit)}" if s.unit != "—" else ""
        items += (
            f'<div class="it-pillar-li"><span>{esc(s.metric)} · {esc(latest)}</span>'
            f"<span>{esc(shown)}{unit}</span></div>"
        )
    render_html(
        f'<div class="it-pillar" style="--pc:{color}">'
        f'<div class="it-pillar-head"><span class="it-pillar-icon">{icon(PILLAR_ICON.get(pillar, "layers"), 17)}</span>'
        f'<span class="it-pillar-name">{esc(pillar)}</span></div>'
        f'<div class="it-pillar-count">{len(rows)}<span class="it-muted">&nbsp;evidence records</span></div>'
        f'<div class="it-pillar-meta">{esc(meta)}</div>{items}</div>'
    )


def metric_series_card(series: MetricSeries) -> None:
    color = PILLAR_COLORS.get(series.pillar, "#94A3B8")
    unit = f"{series.unit}" if series.unit != "—" else "unit not specified"
    lines = ""
    for period in series.periods:
        values = series.values[period]
        if len(values) == 1:
            shown = fmt_number(values[0])
        else:
            shown = " / ".join(fmt_number(v) for v in values) + " ⚠ conflicting"
        lines += (
            f'<div class="it-metric-period"><span>{esc(period)}</span><b>{esc(shown)}</b></div>'
        )
    render_html(
        f'<div class="it-metric" style="--pc:{color}">'
        f'<div class="it-metric-name">{esc(series.metric)}</div>'
        f'<div class="it-metric-unit">{esc(unit)}</div>'
        f'<div style="margin-top:8px">{lines}</div></div>'
    )


def metric_card_grid(series_list: list[MetricSeries], columns: int = 3) -> None:
    for start in range(0, len(series_list), columns):
        chunk = series_list[start:start + columns]
        cols = st.columns(columns, gap="medium")
        for col, series in zip(cols, chunk):
            with col:
                metric_series_card(series)


def status_line(label: str, status) -> str:
    return f"{esc(label)} {status_badge(status)}"
