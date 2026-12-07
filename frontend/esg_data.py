"""Pure-Python adapters that turn the workflow result into display data.

No Streamlit imports here, so everything can be unit-tested directly.

Schema contracts used (all taken from the supplied backend source):

* ``run_esg_workflow`` returns the LangGraph state dict with keys such as
  ``plan``, ``workflow_trace``, ``errors``, ``status``, ``extraction_results``,
  ``evidence_records``, ``esg_classification``, ``conflict_results``,
  ``calculation_results``, ``rag_index_results``, ``rag_results``,
  ``verification_results``, ``compliance_results``,
  ``report_generation_results`` and ``report``.
* Evidence record: ``metric``, ``value``, ``unit``, ``reporting_period``,
  ``status`` and ``source`` (a dict with ``filename`` plus location fields).
  The location field names are read tolerantly, because the supplied code
  uses both ``sheet/page/table/row/paragraph`` (verification) and
  ``sheet_name/page_number/...`` (report and QA).
* Calculation item: ``metric``, ``value``, ``unit``, ``status``, ``formula``,
  ``reporting_period`` or ``previous_period``/``current_period``, ``inputs``.
"""

from __future__ import annotations

import math
import re
from dataclasses import dataclass, field
from datetime import datetime
from typing import Any

PILLARS = ("Environmental", "Social", "Governance")

TOTAL_GHG_METRIC = "Total Scope 1 & 2 GHG Emissions"
WOMEN_REPRESENTATION_METRIC = "Women Employee Representation"


# --------------------------------------------------------------------------
# Generic helpers
# --------------------------------------------------------------------------

def safe_dict(value: Any) -> dict:
    return value if isinstance(value, dict) else {}


def safe_list(value: Any) -> list:
    return value if isinstance(value, list) else []


def dict_items(value: Any) -> list[dict]:
    return [item for item in safe_list(value) if isinstance(item, dict)]


def is_number(value: Any) -> bool:
    return (
        isinstance(value, (int, float))
        and not isinstance(value, bool)
        and math.isfinite(value)
    )


def fmt_number(value: Any, decimals: int = 2) -> str:
    if value is None:
        return "—"
    if not is_number(value):
        return str(value)
    if float(value).is_integer():
        return f"{int(value):,}"
    return f"{value:,.{decimals}f}"


def fmt_size(num_bytes: int | float | None) -> str:
    if not is_number(num_bytes):
        return "—"
    size = float(num_bytes)
    for unit in ("B", "KB", "MB", "GB"):
        if size < 1024 or unit == "GB":
            return f"{size:.0f} {unit}" if unit == "B" else f"{size:.1f} {unit}"
        size /= 1024
    return f"{size:.1f} GB"


def humanize(text: Any) -> str:
    cleaned = str(text if text is not None else "").replace("_", " ").strip()
    if not cleaned:
        return "—"
    return cleaned[:1].upper() + cleaned[1:]


def status_tone(status: Any) -> str:
    """Map a backend status string to a UI tone."""
    s = str(status or "").lower()
    if not s:
        return "neutral"
    if "fail" in s or "conflict" in s or "error" in s or "invalid" in s:
        return "danger"
    if (
        "warn" in s
        or "incomplete" in s
        or "ambiguous" in s
        or "review" in s
        or "missing" in s
        or "no_evidence" in s
        or "single_source" in s
        or "pending" in s
        or "undefined" in s
    ):
        return "warning"
    if s in {
        "completed", "complete", "success", "calculated", "passed",
        "extracted", "disclosed", "corroborated", "ok",
    }:
        return "success"
    if s.endswith("ed") and "not" not in s:
        return "info"
    return "neutral"


# --------------------------------------------------------------------------
# Source locations and evidence rows
# --------------------------------------------------------------------------

_LOCATION_FIELDS = (
    ("Sheet", ("sheet", "sheet_name")),
    ("Page", ("page", "page_number")),
    ("Table", ("table", "table_number")),
    ("Row", ("row", "row_number")),
    ("Paragraph", ("paragraph", "paragraph_number")),
)


def format_location(source: Any) -> str:
    """Readable location such as ``Sheet ESG · Row 4`` or ``Page 3``."""
    source = safe_dict(source)
    parts = []
    for label, keys in _LOCATION_FIELDS:
        for key in keys:
            if source.get(key) is not None:
                parts.append(f"{label} {source[key]}")
                break
    return " · ".join(parts) if parts else "—"


def source_filename(record: dict) -> str:
    source = safe_dict(record.get("source"))
    return str(
        source.get("filename")
        or record.get("source_filename")
        or "Unknown source"
    )


_PILLAR_KEYWORDS = {
    "Environmental": (
        "scope 1", "scope 2", "scope 3", "emission", "ghg", "carbon", "co2",
        "energy", "electricity", "renewable", "water", "waste", "fuel",
        "climate", "biodiversity", "recycl", "effluent",
    ),
    "Social": (
        "employee", "women", "female", "workforce", "gender", "diversity",
        "safety", "injur", "training", "turnover", "attrition", "wage",
        "health", "community", "csr", "human rights", "labour", "labor",
        "retention",
    ),
    "Governance": (
        "board", "director", "independent", "ethic", "corruption", "bribery",
        "whistle", "audit", "compliance", "policy", "governance",
        "shareholder", "committee", "privacy", "cyber",
    ),
}
_BACKEND_PILLAR_KEYS = ("esg_category", "category", "pillar", "esg_pillar")


def classify_pillar(record: dict) -> tuple[str, str]:
    """Return ``(pillar, basis)``.

    ``basis`` is ``"backend"`` when the record itself carries a category and
    ``"keyword"`` when the pillar was inferred from the metric name in the
    frontend (display grouping only).
    """
    for key in _BACKEND_PILLAR_KEYS:
        raw = str(record.get(key) or "").strip().lower()
        if raw.startswith("env"):
            return "Environmental", "backend"
        if raw.startswith("soc"):
            return "Social", "backend"
        if raw.startswith("gov"):
            return "Governance", "backend"

    name = str(record.get("metric") or "").lower()
    scores = {
        pillar: sum(1 for kw in words if kw in name)
        for pillar, words in _PILLAR_KEYWORDS.items()
    }
    best = max(scores.values())
    if best == 0:
        return "Unclassified", "keyword"
    # Tie-break: Governance > Social > Environmental.
    for pillar in ("Governance", "Social", "Environmental"):
        if scores[pillar] == best:
            return pillar, "keyword"
    return "Unclassified", "keyword"


def evidence_rows(records: Any) -> list[dict]:
    rows = []
    for record in dict_items(records):
        source = safe_dict(record.get("source"))
        pillar, basis = classify_pillar(record)
        value = record.get("value")
        rows.append(
            {
                "Pillar": pillar,
                "Metric": record.get("metric") or "Unknown metric",
                "Value": fmt_number(value),
                "Unit": record.get("unit") or "—",
                "Period": record.get("reporting_period") or "—",
                "Source": source_filename(record),
                "Location": format_location(source),
                "Status": humanize(record.get("status")),
                "_value": float(value) if is_number(value) else None,
                "_basis": basis,
            }
        )
    return rows


def public_columns(rows: list[dict]) -> list[dict]:
    """Strip private (underscore) keys before showing rows in a table."""
    return [
        {k: v for k, v in row.items() if not k.startswith("_")}
        for row in rows
    ]


# --------------------------------------------------------------------------
# Metric series (reporting-period comparisons)
# --------------------------------------------------------------------------

def period_sort_key(period: str) -> tuple:
    years = re.findall(r"\d{4}", str(period))
    if years:
        return (0, tuple(int(y) for y in years), str(period))
    return (1, (), str(period))


@dataclass
class MetricSeries:
    pillar: str
    metric: str
    unit: str
    values: dict = field(default_factory=dict)   # period -> [distinct values]
    sources: dict = field(default_factory=dict)  # period -> [filenames]

    @property
    def periods(self) -> list[str]:
        return sorted(self.values, key=period_sort_key)

    @property
    def ambiguous_periods(self) -> list[str]:
        return [p for p in self.periods if len(self.values[p]) > 1]

    @property
    def label(self) -> str:
        return (
            f"{self.metric} ({self.unit})"
            if self.unit and self.unit != "—"
            else self.metric
        )


def build_metric_series(rows: list[dict]) -> list[MetricSeries]:
    index: dict[tuple, MetricSeries] = {}
    for row in rows:
        if row.get("_value") is None:
            continue
        key = (row["Pillar"], row["Metric"], row["Unit"])
        series = index.setdefault(
            key, MetricSeries(row["Pillar"], row["Metric"], row["Unit"])
        )
        period = row["Period"]
        bucket = series.values.setdefault(period, [])
        if row["_value"] not in bucket:
            bucket.append(row["_value"])
        src = series.sources.setdefault(period, [])
        if row["Source"] not in src:
            src.append(row["Source"])
    order = {p: i for i, p in enumerate(PILLARS)}
    return sorted(
        index.values(),
        key=lambda s: (order.get(s.pillar, 99), s.metric.lower()),
    )


def series_chart_records(series_list: list[MetricSeries]) -> tuple[list[dict], int]:
    """Chart rows for unambiguous values; count of excluded (conflicting) points."""
    records, excluded = [], 0
    for series in series_list:
        for period in series.periods:
            values = series.values[period]
            if len(values) == 1:
                records.append(
                    {"Metric": series.label, "Period": period, "Value": values[0]}
                )
            else:
                excluded += 1
    return records, excluded


# --------------------------------------------------------------------------
# Calculations
# --------------------------------------------------------------------------

def calc_period_label(item: dict) -> str:
    if item.get("reporting_period"):
        return str(item["reporting_period"])
    previous, current = item.get("previous_period"), item.get("current_period")
    if previous and current:
        return f"{previous} → {current}"
    return "—"


def ghg_breakdown(calc_items: list[dict]) -> tuple[list[dict], list[dict], str]:
    """Scope 1 / Scope 2 components and totals per period (calculated only)."""
    components, totals, unit = [], [], "tCO2e"
    for item in calc_items:
        if (
            item.get("metric") != TOTAL_GHG_METRIC
            or item.get("status") != "calculated"
            or not is_number(item.get("value"))
        ):
            continue
        period = str(item.get("reporting_period") or "—")
        unit = item.get("unit") or unit
        totals.append({"Period": period, "Total": float(item["value"])})
        inputs = safe_dict(item.get("inputs"))
        for label, key in (("Scope 1", "scope_1"), ("Scope 2", "scope_2")):
            part = safe_dict(inputs.get(key))
            if part.get("status") == "success" and is_number(part.get("value")):
                components.append(
                    {"Period": period, "Component": label, "Value": float(part["value"])}
                )
    return components, totals, unit


def change_records(calc_items: list[dict]) -> list[dict]:
    """Calculated period-over-period percentage changes."""
    records = []
    for item in calc_items:
        if (
            item.get("status") == "calculated"
            and item.get("unit") == "%"
            and item.get("previous_period")
            and item.get("current_period")
            and is_number(item.get("value"))
        ):
            value = float(item["value"])
            records.append(
                {
                    "Label": str(item.get("metric")),
                    "Periods": calc_period_label(item),
                    "Value": value,
                    "Direction": (
                        "Decrease" if value < 0
                        else "Increase" if value > 0 else "No change"
                    ),
                }
            )
    return records


def percentage_records(calc_items: list[dict], metric: str) -> list[dict]:
    records = []
    for item in calc_items:
        if (
            item.get("metric") == metric
            and item.get("status") == "calculated"
            and is_number(item.get("value"))
        ):
            records.append(
                {"Period": str(item.get("reporting_period") or "—"),
                 "Value": float(item["value"])}
            )
    return sorted(records, key=lambda r: period_sort_key(r["Period"]))


def describe_inputs(inputs: Any) -> list[dict]:
    rows = []
    for key, value in safe_dict(inputs).items():
        if not isinstance(value, dict):
            continue
        labels = []
        for src in safe_list(value.get("sources")):
            if isinstance(src, dict):
                location = format_location(safe_dict(src.get("location")))
                name = str(src.get("filename", "unknown"))
                labels.append(name if location == "—" else f"{name} ({location})")
            elif src:
                labels.append(str(src))
        rows.append(
            {
                "Input": humanize(key),
                "Value": fmt_number(value.get("value")) if "value" in value else "—",
                "Status": humanize(value.get("status")),
                "Sources": "; ".join(dict.fromkeys(labels)) or "—",
            }
        )
    return rows


# --------------------------------------------------------------------------
# Classification, compliance, trace
# --------------------------------------------------------------------------

def classification_records(classification: Any) -> list[dict]:
    """Per-document category counts from ``esg_classification``."""
    records = []
    for filename, details in safe_dict(classification).items():
        categories = safe_dict(safe_dict(details).get("categories"))
        for category, count in categories.items():
            if is_number(count):
                records.append(
                    {"Document": str(filename), "Category": str(category),
                     "Count": float(count)}
                )
    return records


def item_name(item: Any) -> str:
    if isinstance(item, dict):
        for key in ("metric", "metric_name", "name", "label"):
            if item.get(key):
                return str(item[key])
        return "Unnamed item"
    return str(item)


def item_reason(item: Any) -> str:
    if isinstance(item, dict):
        for key in ("reason", "message", "detail", "description"):
            if item.get(key):
                return str(item[key])
    return ""


def expected_metric_rows(compliance: dict) -> list[dict]:
    disclosed = safe_list(compliance.get("disclosed"))
    missing = safe_list(compliance.get("missing"))
    review = safe_list(compliance.get("review_required"))

    order: list[str] = []
    state: dict[str, dict] = {}

    def entry(name: str) -> dict:
        key = name.strip().lower()
        if key not in state:
            state[key] = {"name": name, "disclosed": False, "missing": False,
                          "review": False, "detail": ""}
            order.append(key)
        return state[key]

    for item in disclosed:
        entry(item_name(item))["disclosed"] = True
    for item in missing:
        e = entry(item_name(item))
        e["missing"] = True
        e["detail"] = e["detail"] or item_reason(item)
    for item in review:
        e = entry(item_name(item))
        e["review"] = True
        e["detail"] = item_reason(item) or e["detail"]

    rows = []
    for key in order:
        e = state[key]
        if e["missing"]:
            status = "Missing evidence"
        elif e["review"] and e["disclosed"]:
            status = "Disclosed · review required"
        elif e["review"]:
            status = "Review required"
        else:
            status = "Disclosed"
        rows.append({"Metric": e["name"], "Status": status, "Detail": e["detail"] or "—"})
    return rows


def flatten_records(items: Any, max_len: int = 180) -> list[dict]:
    """Flatten a list of dicts for table display (nested values become text)."""
    import json

    rows = []
    for item in safe_list(items):
        if isinstance(item, dict):
            row = {}
            for key, value in item.items():
                if isinstance(value, (dict, list)):
                    if isinstance(value, list) and all(
                        not isinstance(v, (dict, list)) for v in value
                    ):
                        text = ", ".join(str(v) for v in value)
                    else:
                        text = json.dumps(value, default=str, ensure_ascii=False)
                    value = text if len(text) <= max_len else text[: max_len - 1] + "…"
                row[humanize(key)] = value
            rows.append(row)
        else:
            rows.append({"Item": str(item)})
    return rows


def parse_timestamp(value: Any) -> datetime | None:
    try:
        return datetime.fromisoformat(str(value).replace("Z", "+00:00"))
    except (TypeError, ValueError):
        return None


def trace_rows(trace: list[dict]) -> list[dict]:
    rows, previous = [], None
    for event in trace:
        stamp = parse_timestamp(event.get("timestamp"))
        delta = None
        if stamp is not None and previous is not None:
            try:
                delta = round((stamp - previous).total_seconds(), 1)
            except TypeError:
                delta = None
        if stamp is not None:
            previous = stamp
        rows.append(
            {
                "Agent": event.get("agent", "Unknown"),
                "Event": humanize(event.get("event")),
                "Message": event.get("message", ""),
                "Time (UTC)": stamp.strftime("%H:%M:%S") if stamp else "—",
                "Since previous (s)": delta,
                "_event": event.get("event"),
            }
        )
    return rows


# --------------------------------------------------------------------------
# Aggregate view
# --------------------------------------------------------------------------

class AnalysisView:
    """Read-only, defensively-normalised view of one workflow result."""

    def __init__(self, result: Any):
        self.raw: dict | None = result if isinstance(result, dict) else None
        r = self.raw or {}
        self.has_result = self.raw is not None

        self.status = r.get("status")
        self.plan = dict_items(r.get("plan"))
        self.trace = dict_items(r.get("workflow_trace"))
        self.errors = [str(e) for e in safe_list(r.get("errors"))]

        self.extraction_results = dict_items(r.get("extraction_results"))
        self.extracted_documents = dict_items(r.get("extracted_documents"))
        self.classification = safe_dict(r.get("esg_classification"))

        self.evidence_records = dict_items(r.get("evidence_records"))
        self.rows = evidence_rows(self.evidence_records)
        self.series = build_metric_series(self.rows)

        self.rag_index_results = dict_items(r.get("rag_index_results"))
        self.rag_results = safe_list(r.get("rag_results"))

        calculations = safe_dict(r.get("calculation_results"))
        self.calc_summary = safe_dict(calculations.get("summary"))
        self.calc_items = dict_items(
            calculations.get("calculations", calculations.get("results"))
        )

        conflicts = safe_dict(r.get("conflict_results"))
        self.conflict_summary = safe_dict(conflicts.get("summary"))
        self.comparisons = dict_items(
            conflicts.get("comparisons", conflicts.get("results"))
        )

        self.verification = safe_dict(r.get("verification_results"))
        self.verification_summary = safe_dict(self.verification.get("summary"))

        self.compliance = safe_dict(r.get("compliance_results"))
        self.compliance_summary = safe_dict(self.compliance.get("summary"))

        self.report_result = safe_dict(r.get("report_generation_results"))
        self.report = safe_dict(r.get("report"))
        self.report_files = safe_dict(self.report_result.get("files"))

    # ---- derived -------------------------------------------------------
    @property
    def confirmed_conflicts(self) -> list[dict]:
        return [c for c in self.comparisons if c.get("status") == "conflict"]

    @property
    def review_comparisons(self) -> list[dict]:
        return [c for c in self.comparisons if c.get("requires_review")]

    @property
    def documents_processed(self) -> int:
        return len(self.extraction_results)

    @property
    def has_indexed_documents(self) -> bool:
        return any(
            item.get("status") == "success"
            and is_number(item.get("indexed_count"))
            and item.get("indexed_count", 0) > 0
            for item in self.rag_index_results
        )

    @property
    def indexed_chunk_count(self) -> int:
        return int(
            sum(
                item.get("indexed_count", 0)
                for item in self.rag_index_results
                if is_number(item.get("indexed_count"))
            )
        )

    @property
    def completeness_percent(self) -> float | None:
        value = self.compliance_summary.get("disclosure_completeness_percent")
        if not is_number(value):
            return None
        return max(0.0, min(float(value), 100.0))

    @property
    def workflow_failed(self) -> bool:
        return "fail" in str(self.status or "").lower()

    def series_for(self, pillar: str) -> list[MetricSeries]:
        return [s for s in self.series if s.pillar == pillar]

    def rows_for(self, pillar: str) -> list[dict]:
        return [r for r in self.rows if r["Pillar"] == pillar]

    @property
    def keyword_grouped_count(self) -> int:
        return sum(1 for r in self.rows if r["_basis"] == "keyword")
