"""Page 6 — Report Centre."""

from __future__ import annotations

import json
from pathlib import Path

import streamlit as st

import backend_bridge
from components.common import (
    banner, empty_state, panel_header, section_title, stretch_download,
)
from components.metric_cards import kpi_row, status_kpi, completeness_ring
from components.tables import html_table, records_table
from esg_data import (
    AnalysisView, calc_period_label, fmt_number, format_location, humanize,
    safe_dict, safe_list,
)
from ui_config import PROJECT_ROOT, REPORT_DIR



def _resolve(path_value, default_name: str) -> Path:
    candidates = []
    if path_value:
        p = Path(str(path_value))
        candidates.append(p)
        if not p.is_absolute():
            candidates.append(PROJECT_ROOT / p)
    candidates.append(REPORT_DIR / default_name)
    for candidate in candidates:
        if candidate.exists():
            return candidate
    return candidates[0] if candidates else REPORT_DIR / default_name


def _load_bytes(path: Path) -> bytes | None:
    try:
        return path.read_bytes() if path.exists() else None
    except OSError:
        return None


def render(view: AnalysisView) -> None:
    if not view.has_result:
        empty_state(
            "No report available",
            "Reports are generated at the end of an analysis run. Run an analysis to create them.",
            "file",
            cta_label="Go to Document Intelligence",
            cta_page="documents",
            cta_key="reports_empty_cta",
        )
        return

    report_status = view.report_result.get("status")
    report = view.report
    if report_status != "success" and not report:
        banner("danger", "Report generation did not complete",
               str(view.report_result.get("error", "The workflow returned no report.")))
        return

    # --- Files: prefer files written by the backend, fall back to memory ----
    use_disk = report_status == "success"
    json_bytes = md_bytes = None
    if use_disk:
        json_bytes = _load_bytes(_resolve(view.report_files.get("json_path"), "ESG_Analysis_Report.json"))
        md_bytes = _load_bytes(_resolve(view.report_files.get("markdown_path"), "ESG_Analysis_Report.md"))
    json_from_memory = md_from_memory = False
    if json_bytes is None and report:
        json_bytes = json.dumps(report, indent=4, ensure_ascii=False, default=str).encode("utf-8")
        json_from_memory = True
    if md_bytes is None and report and backend_bridge.format_markdown_report:
        try:
            md_bytes = backend_bridge.format_markdown_report(report).encode("utf-8")
            md_from_memory = True
        except Exception:
            md_bytes = None

    summary = safe_dict(report.get("executive_summary"))
    kpi_row([
        dict(label="Report status", value=humanize(report_status), icon_name="file",
             tone="green" if report_status == "success" else "amber", small=True,
             sub=f"Generated {report.get('generated_at', '—')}"),
        dict(label="Documents processed", value=summary.get("documents_processed", "—"),
             icon_name="file", tone="blue"),
        dict(label="Evidence records", value=summary.get("evidence_records_extracted", "—"),
             icon_name="database", tone="green"),
        dict(label="Confirmed conflicts", value=summary.get("confirmed_conflicts", "—"),
             icon_name="alert", tone="red" if summary.get("confirmed_conflicts") else "slate"),
    ])
    st.write("")

    with st.container(border=True):
        panel_header("Downloads", "Exports of the generated report", "report_generation_results")
        d1, d2 = st.columns(2, gap="medium")
        with d1:
            if json_bytes is not None:
                stretch_download("Download JSON report", data=json_bytes,
                                 file_name="ESG_Analysis_Report.json", mime="application/json",
                                 key="download_json_report", icon=":material/data_object:")
            else:
                st.warning("JSON report is not available.")
        with d2:
            if md_bytes is not None:
                stretch_download("Download Markdown report", data=md_bytes,
                                 file_name="ESG_Analysis_Report.md", mime="text/markdown",
                                 key="download_md_report", type="primary", icon=":material/description:")
            else:
                st.warning("Markdown report is not available.")
        if json_from_memory or md_from_memory:
            st.caption("The saved report file was not found on disk, so the download was rebuilt "
                       "from the in-memory report.")
        elif view.report_files:
            st.caption(f"Saved by the backend to: {view.report_files.get('json_path', '—')} and "
                       f"{view.report_files.get('markdown_path', '—')}")

    section_title("Report contents")
    verification = safe_dict(report.get("verification"))
    compliance = safe_dict(report.get("compliance"))
    comp_summary = safe_dict(compliance.get("summary"))

    tabs = st.tabs(["Executive summary", "Calculations", "Conflicts", "Verification",
                    "Disclosure", "Evidence lineage", "Limitations"])

    with tabs[0]:
        c1, c2 = st.columns(2, gap="medium")
        with c1:
            status_kpi("Workflow status", report.get("workflow_status"), icon_name="activity")
        with c2:
            status_kpi("Verification status", summary.get("verification_status"), icon_name="shield")
        st.write("")
        rows = [
            {"Measure": "Documents processed", "Value": summary.get("documents_processed", "—")},
            {"Measure": "Evidence records extracted", "Value": summary.get("evidence_records_extracted", "—")},
            {"Measure": "Successful calculations", "Value": summary.get("calculations_successful", "—")},
            {"Measure": "Confirmed conflicts", "Value": summary.get("confirmed_conflicts", "—")},
        ]
        html_table(["Measure", "Value"], rows)

    with tabs[1]:
        calcs = [c for c in safe_list(report.get("calculations")) if isinstance(c, dict)]
        if calcs:
            html_table(
                ["Metric", "Period", "Value", "Unit", "Status", "Formula"],
                [{"Metric": c.get("metric", c.get("name", "Unknown")),
                  "Period": calc_period_label(c), "Value": fmt_number(c.get("value")),
                  "Unit": c.get("unit") or "—", "Status": humanize(c.get("status")),
                  "Formula": c.get("formula") or "—"} for c in calcs],
                status_columns=("Status",),
            )
        else:
            empty_state("No calculations in report", "The report contains no calculation results.", "activity", compact=True)

    with tabs[2]:
        csum = safe_dict(report.get("conflict_summary"))
        if csum:
            kpi_row([dict(label=humanize(k), value=csum.get(k, 0), icon_name="search", tone="slate")
                     for k in ("total_comparisons", "single_source", "corroborated", "conflicts", "requires_review")])
            st.write("")
        details = safe_list(report.get("conflict_details"))
        if details:
            records_table(details)
        else:
            empty_state("No comparison details", "The report contains no conflict comparison records.", "search", compact=True)

    with tabs[3]:
        st.markdown(f"**Overall status:** {humanize(verification.get('overall_status'))}")
        for label, key, fn in (("Failed checks", "failed_checks", st.error),
                               ("Warnings", "warnings", st.warning)):
            items = safe_list(verification.get(key))
            if items:
                with st.expander(f"{label} ({len(items)})", expanded=True):
                    for message in items:
                        fn(str(message))
        passed = safe_list(verification.get("passed"))
        if passed:
            with st.expander(f"Passed checks ({len(passed)})"):
                for message in passed:
                    st.markdown(f"- {message}")
        if not (passed or safe_list(verification.get("warnings")) or safe_list(verification.get("failed_checks"))):
            empty_state("No verification details", "The report contains no verification findings.", "shield", compact=True)

    with tabs[4]:
        if comp_summary:
            pct = comp_summary.get("disclosure_completeness_percent")
            completeness_ring(
                max(0.0, min(float(pct), 100.0)) if isinstance(pct, (int, float)) else None,
                [("Expected metrics", comp_summary.get("total_expected_metrics", "—")),
                 ("Disclosed", comp_summary.get("disclosed_metrics", "—")),
                 ("Missing evidence", comp_summary.get("missing_disclosures", "—")),
                 ("Manual review", comp_summary.get("items_requiring_review", "—"))],
            )
            st.write("")
            for item in safe_list(compliance.get("missing")):
                st.warning(f"Missing evidence: {item.get('metric', item) if isinstance(item, dict) else item}")
            for item in safe_list(compliance.get("review_required")):
                if isinstance(item, dict):
                    st.info(f"Manual review: {item.get('metric', 'Unknown')} — {item.get('reason', 'Review required')}")
            if compliance.get("disclaimer"):
                st.caption(str(compliance["disclaimer"]))
        else:
            empty_state("No disclosure data in report", "The report contains no compliance summary.", "shield", compact=True)

    with tabs[5]:
        records = [r for r in safe_list(report.get("evidence_records")) if isinstance(r, dict)]
        if records:
            html_table(
                ["Metric", "Value", "Unit", "Period", "Source", "Location"],
                [{"Metric": r.get("metric", "Unknown"), "Value": fmt_number(r.get("value")),
                  "Unit": r.get("unit") or "—", "Period": r.get("reporting_period") or "—",
                  "Source": safe_dict(r.get("source")).get("filename", r.get("source_filename", "Unknown")),
                  "Location": format_location(r.get("source"))} for r in records],
            )
        else:
            empty_state("No evidence lineage", "The report contains no evidence records.", "link", compact=True)

    with tabs[6]:
        limits = safe_list(report.get("limitations"))
        if limits:
            for line in limits:
                st.markdown(f"- {line}")
        else:
            st.caption("The report contains no limitations section.")

    section_title("Full report preview")
    with st.expander("Open the full Markdown report", expanded=False):
        if md_bytes is not None:
            with st.container(key="it_report_preview"):
                st.markdown(md_bytes.decode("utf-8", errors="replace"))
        else:
            st.info("The Markdown report is not available for preview.")
    with st.expander("View structured JSON"):
        if report:
            st.json(report, expanded=False)
        else:
            st.info("No structured report is available.")
