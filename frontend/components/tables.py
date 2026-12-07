"""Table helpers: styled HTML tables (with badges) and dataframe wrappers."""

from __future__ import annotations

import pandas as pd

from components.common import (
    PILLAR_BADGE, badge, esc, render_html, stretch_dataframe,
)
from esg_data import flatten_records, public_columns, status_tone


def html_table(
    columns: list[str],
    rows: list[dict],
    *,
    status_columns: tuple[str, ...] = (),
    pillar_columns: tuple[str, ...] = (),
) -> None:
    head = "".join(f"<th>{esc(c)}</th>" for c in columns)
    body = ""
    for row in rows:
        cells = ""
        for column in columns:
            value = row.get(column, "")
            if column in status_columns:
                cells += f"<td>{badge(str(value), status_tone(value))}</td>"
            elif column in pillar_columns:
                cells += f'<td>{badge(str(value), PILLAR_BADGE.get(str(value), "neutral"))}</td>'
            else:
                shown = "—" if value is None or value == "" else value
                cells += f"<td>{esc(shown)}</td>"
        body += f"<tr>{cells}</tr>"
    render_html(
        f'<div class="it-table-wrap"><table class="it-table"><thead><tr>{head}</tr></thead>'
        f"<tbody>{body}</tbody></table></div>"
    )


def evidence_table(rows: list[dict], *, height: int | None = None, drop: tuple[str, ...] = ()) -> None:
    visible = public_columns(rows)
    if drop:
        visible = [{k: v for k, v in r.items() if k not in drop} for r in visible]
    kwargs = {"height": height} if height else {}
    stretch_dataframe(pd.DataFrame(visible), **kwargs)


def records_table(items, *, height: int | None = None) -> None:
    rows = flatten_records(items)
    if not rows:
        return
    kwargs = {"height": height} if height else {}
    stretch_dataframe(pd.DataFrame(rows), **kwargs)
