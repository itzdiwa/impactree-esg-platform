"""Shared rendering helpers: escaping, icons, badges, panels, empty states
and version-tolerant 'stretch' wrappers for Streamlit widgets."""

from __future__ import annotations

import html as _html

import streamlit as st

from esg_data import humanize, status_tone
from ui_state import go_to

# --------------------------------------------------------------------------
# Icons (Feather/Lucide-style 24px stroke icons, inline SVG)
# --------------------------------------------------------------------------

_ICONS = {
    "file": '<path d="M14 2H6a2 2 0 0 0-2 2v16a2 2 0 0 0 2 2h12a2 2 0 0 0 2-2V8z"/><polyline points="14 2 14 8 20 8"/><line x1="16" y1="13" x2="8" y2="13"/><line x1="16" y1="17" x2="8" y2="17"/>',
    "database": '<ellipse cx="12" cy="5" rx="9" ry="3"/><path d="M21 12c0 1.66-4 3-9 3s-9-1.34-9-3"/><path d="M3 5v14c0 1.66 4 3 9 3s9-1.34 9-3V5"/>',
    "check-circle": '<path d="M22 11.08V12a10 10 0 1 1-5.93-9.14"/><polyline points="22 4 12 14.01 9 11.01"/>',
    "alert": '<path d="M10.29 3.86L1.82 18a2 2 0 0 0 1.71 3h16.94a2 2 0 0 0 1.71-3L13.71 3.86a2 2 0 0 0-3.42 0z"/><line x1="12" y1="9" x2="12" y2="13"/><line x1="12" y1="17" x2="12.01" y2="17"/>',
    "pie": '<path d="M21.21 15.89A10 10 0 1 1 8 2.83"/><path d="M22 12A10 10 0 0 0 12 2v10z"/>',
    "shield": '<path d="M12 22s8-4 8-10V5l-8-3-8 3v7c0 6 8 10 8 10z"/><polyline points="9 12 11 14 15 10"/>',
    "activity": '<polyline points="22 12 18 12 15 21 9 3 6 12 2 12"/>',
    "leaf": '<path d="M11 20A7 7 0 0 1 9.8 6.1C15.5 5 17 4.48 19 2c1 2 2 4.18 2 8 0 5.5-4.78 10-10 10z"/><path d="M2 21c0-3 1.85-5.36 5.08-6C9.5 14.52 12 13 13 12"/>',
    "users": '<path d="M17 21v-2a4 4 0 0 0-4-4H5a4 4 0 0 0-4 4v2"/><circle cx="9" cy="7" r="4"/><path d="M23 21v-2a4 4 0 0 0-3-3.87"/><path d="M16 3.13a4 4 0 0 1 0 7.75"/>',
    "briefcase": '<rect x="2" y="7" width="20" height="14" rx="2"/><path d="M16 21V5a2 2 0 0 0-2-2h-4a2 2 0 0 0-2 2v16"/>',
    "upload": '<polyline points="16 16 12 12 8 16"/><line x1="12" y1="12" x2="12" y2="21"/><path d="M20.39 18.39A5 5 0 0 0 18 9h-1.26A8 8 0 1 0 3 16.3"/>',
    "message": '<path d="M21 15a2 2 0 0 1-2 2H7l-4 4V5a2 2 0 0 1 2-2h14a2 2 0 0 1 2 2z"/>',
    "download": '<path d="M21 15v4a2 2 0 0 1-2 2H5a2 2 0 0 1-2-2v-4"/><polyline points="7 10 12 15 17 10"/><line x1="12" y1="15" x2="12" y2="3"/>',
    "inbox": '<polyline points="22 12 16 12 14 15 10 15 8 12 2 12"/><path d="M5.45 5.11L2 12v6a2 2 0 0 0 2 2h16a2 2 0 0 0 2-2v-6l-3.45-6.89A2 2 0 0 0 16.76 4H7.24a2 2 0 0 0-1.79 1.11z"/>',
    "clock": '<circle cx="12" cy="12" r="10"/><polyline points="12 6 12 12 16 14"/>',
    "check": '<polyline points="20 6 9 17 4 12"/>',
    "x": '<line x1="18" y1="6" x2="6" y2="18"/><line x1="6" y1="6" x2="18" y2="18"/>',
    "circle": '<circle cx="12" cy="12" r="9"/>',
    "link": '<path d="M10 13a5 5 0 0 0 7.54.54l3-3a5 5 0 0 0-7.07-7.07l-1.72 1.71"/><path d="M14 11a5 5 0 0 0-7.54-.54l-3 3a5 5 0 0 0 7.07 7.07l1.71-1.71"/>',
    "search": '<circle cx="11" cy="11" r="8"/><line x1="21" y1="21" x2="16.65" y2="16.65"/>',
    "layers": '<polygon points="12 2 2 7 12 12 22 7 12 2"/><polyline points="2 17 12 22 22 17"/><polyline points="2 12 12 17 22 12"/>',
}


def icon(name: str, size: int = 18) -> str:
    body = _ICONS.get(name, _ICONS["circle"])
    return (
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{size}" height="{size}" '
        'viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" '
        f'stroke-linecap="round" stroke-linejoin="round">{body}</svg>'
    )


PILLAR_ICON = {
    "Environmental": "leaf",
    "Social": "users",
    "Governance": "briefcase",
    "Unclassified": "layers",
}
PILLAR_BADGE = {
    "Environmental": "env",
    "Social": "soc",
    "Governance": "gov",
}

# --------------------------------------------------------------------------
# HTML helpers
# --------------------------------------------------------------------------


def esc(value) -> str:
    """Escape for HTML and collapse whitespace (keeps markdown HTML blocks intact)."""
    if value is None:
        return ""
    return _html.escape(" ".join(str(value).split()), quote=True)


def render_html(markup: str) -> None:
    """Render trusted-structure HTML. All dynamic text must go through esc()."""
    compact = "".join(line.strip() for line in markup.strip().splitlines())
    st.markdown(compact, unsafe_allow_html=True)


def badge(text: str, tone: str = "neutral") -> str:
    return f'<span class="it-badge it-badge-{tone}">{esc(text)}</span>'


def status_badge(status, label: str | None = None) -> str:
    return badge(label or humanize(status), status_tone(status))


def panel_header(title: str, subtitle: str | None = None, tag: str | None = None) -> None:
    sub = f'<div class="it-panel-sub">{esc(subtitle)}</div>' if subtitle else ""
    tag_html = f'<span class="it-tag">{esc(tag)}</span>' if tag else ""
    render_html(
        f'<div class="it-panel-head"><div><div class="it-panel-title">{esc(title)}</div>'
        f"{sub}</div>{tag_html}</div>"
    )


def section_title(text: str) -> None:
    render_html(f'<div class="it-section-title">{esc(text)}</div>')


def banner(tone: str, title: str, message: str = "") -> None:
    msg = f"<span>{esc(message)}</span>" if message else ""
    render_html(
        f'<div class="it-banner it-banner-{tone}"><div><b>{esc(title)}</b>{msg}</div></div>'
    )


def empty_state(
    title: str,
    message: str,
    icon_name: str = "inbox",
    *,
    compact: bool = False,
    cta_label: str | None = None,
    cta_page: str | None = None,
    cta_key: str | None = None,
) -> None:
    cls = "it-empty it-empty-sm" if compact else "it-empty"
    render_html(
        f'<div class="{cls}"><div class="it-empty-icon">{icon(icon_name, 24)}</div>'
        f'<div class="it-empty-title">{esc(title)}</div>'
        f'<div class="it-empty-text">{esc(message)}</div></div>'
    )
    if cta_label and cta_page and cta_key:
        _, middle, _ = st.columns([1, 1, 1])
        with middle:
            stretch_button(
                cta_label,
                key=cta_key,
                type="primary",
                on_click=go_to,
                args=(cta_page,),
            )


# --------------------------------------------------------------------------
# Streamlit version tolerance: width="stretch" (new) vs use_container_width
# --------------------------------------------------------------------------

_STRETCH = {"modern": None}


def _stretch_call(fn, *args, **kwargs):
    if _STRETCH["modern"] is not False:
        try:
            result = fn(*args, width="stretch", **kwargs)
            _STRETCH["modern"] = True
            return result
        except TypeError:
            pass
        except Exception as exc:  # StreamlitAPIException on older versions
            if "width" not in str(exc).lower():
                raise
        _STRETCH["modern"] = False
    return fn(*args, use_container_width=True, **kwargs)


def stretch_button(label, **kwargs):
    return _stretch_call(st.button, label, **kwargs)


def stretch_download(label, **kwargs):
    return _stretch_call(st.download_button, label, **kwargs)


def stretch_dataframe(data, **kwargs):
    kwargs.setdefault("hide_index", True)
    return _stretch_call(st.dataframe, data, **kwargs)
