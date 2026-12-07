"""Impactree design system: one scoped stylesheet.

Tokens
------
Workspace  #F4F6F9   Panels  #FFFFFF   Border  #E3E8EF
Sidebar    #0F1B2D (navy)
Primary    #059669 / #10B981 (emerald)
Pillars    E #2F9E73 · S #3E7BD1 · G #8B6BC4
Status     success #059669 · warning #B45309 · danger #B91C1C · info #1D4ED8
All custom classes are prefixed ``it-`` to avoid leaking into Streamlit.
"""

import streamlit as st

CSS = """
<style>
@import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700&display=swap');

:root {
  --it-bg: #F4F6F9;
  --it-panel: #FFFFFF;
  --it-border: #E3E8EF;
  --it-border-strong: #CBD5E1;
  --it-text: #0F172A;
  --it-text-2: #334155;
  --it-muted: #64748B;
  --it-navy: #0F1B2D;
  --it-navy-2: #16263D;
  --it-green: #059669;
  --it-green-2: #10B981;
  --it-green-soft: #ECFDF5;
  --it-env: #2F9E73;
  --it-soc: #3E7BD1;
  --it-gov: #8B6BC4;
  --it-warn: #B45309;
  --it-warn-soft: #FFFBEB;
  --it-danger: #B91C1C;
  --it-danger-soft: #FEF2F2;
  --it-info: #1D4ED8;
  --it-info-soft: #EFF6FF;
  --it-shadow: 0 1px 2px rgba(15,23,42,.04), 0 1px 3px rgba(15,23,42,.06);
}

/* ---------- Base ---------- */
.stApp, .stApp p, .stApp label, .stApp li, .stApp input, .stApp textarea,
.stApp button, .stApp h1, .stApp h2, .stApp h3, .stApp h4, .stApp td, .stApp th {
  font-family: 'Inter', 'Segoe UI', system-ui, -apple-system, sans-serif;
}
.stApp { background: var(--it-bg); color: var(--it-text); }
[data-testid="stHeader"] { background: transparent; }
[data-testid="stDecoration"], #MainMenu, footer, .stDeployButton, [data-testid="stAppDeployButton"] { display: none !important; }
.block-container { max-width: 1480px; padding: 1.2rem 2rem 3rem 2rem; }

.stMarkdown h1, .stMarkdown h2, .stMarkdown h3, .stMarkdown h4 {
  color: var(--it-text); letter-spacing: -0.01em;
}
.stMarkdown p, .stMarkdown li { color: var(--it-text-2); font-size: .93rem; line-height: 1.65; }
[data-testid="stCaptionContainer"] { color: var(--it-muted); }

/* ---------- Sidebar ---------- */
[data-testid="stSidebar"] {
  background: var(--it-navy);
  border-right: 1px solid rgba(255,255,255,.06);
}
[data-testid="stSidebar"] > div:first-child { padding-top: .6rem; }
[data-testid="stSidebar"] hr { border-color: rgba(255,255,255,.08) !important; }
[data-testid="stSidebar"] p, [data-testid="stSidebar"] label,
[data-testid="stSidebar"] span { color: #C7D2E0; }

[data-testid="stSidebar"] [data-testid="stRadio"] > label { display: none; }
[data-testid="stSidebar"] [role="radiogroup"] { gap: 3px; }
[data-testid="stSidebar"] [data-testid="stRadioOption"] {
  width: 100%; padding: 10px 12px; border-radius: 10px;
  border-left: 3px solid transparent; cursor: pointer;
  transition: background .12s ease;
}
[data-testid="stSidebar"] [data-testid="stRadioOption"]:hover { background: rgba(255,255,255,.06); }
[data-testid="stSidebar"] [data-testid="stRadioOption"][data-selected="true"] {
  background: rgba(16,185,129,.16); border-left-color: var(--it-green-2);
}
/* hide the radio dot (first child block inside the option) */
[data-testid="stSidebar"] [data-testid="stRadioOption"] > div > div:first-child:not([data-testid]) {
  display: none;
}
[data-testid="stSidebar"] [data-testid="stRadioOption"] p {
  color: #C7D2E0; font-size: .9rem; font-weight: 550; margin: 0;
}
[data-testid="stSidebar"] [data-testid="stRadioOption"][data-selected="true"] p { color: #FFFFFF; }

[data-testid="stSidebar"] .stButton > button {
  background: transparent; color: #C7D2E0; border: 1px solid rgba(255,255,255,.16);
  border-radius: 10px; min-height: 2.3rem; font-weight: 550;
}
[data-testid="stSidebar"] .stButton > button:hover {
  border-color: var(--it-green-2); color: #FFFFFF; background: rgba(16,185,129,.1);
}

.it-brand { display:flex; align-items:center; gap:12px; padding: 6px 4px 14px 4px; }
.it-brand-mark {
  width: 38px; height: 38px; border-radius: 11px; display:grid; place-items:center;
  background: linear-gradient(135deg, #10B981, #047857); color:#fff;
  box-shadow: 0 4px 12px rgba(16,185,129,.35);
}
.it-brand-name { color:#fff; font-size: 1.18rem; font-weight: 700; letter-spacing: -0.02em; line-height:1.1; }
.it-brand-sub { color:#8FA3BC; font-size: .72rem; margin-top: 2px; letter-spacing:.02em; }
.it-side-label { color:#7F93AD; font-size:.68rem; font-weight:600; letter-spacing:.09em; text-transform:uppercase; margin: 14px 4px 6px 4px; }
.it-side-card {
  background: var(--it-navy-2); border:1px solid rgba(255,255,255,.07);
  border-radius: 12px; padding: 12px 14px; margin-bottom: 10px;
}
.it-side-row { display:flex; justify-content:space-between; gap:10px; font-size:.78rem; padding: 3px 0; }
.it-side-row span:first-child { color:#8FA3BC; }
.it-side-row span:last-child { color:#E2E8F0; font-weight:550; text-align:right; }
.it-dot { display:inline-block; width:8px; height:8px; border-radius:50%; margin-right:7px; }
.it-dot-on { background: #10B981; box-shadow: 0 0 0 3px rgba(16,185,129,.2); }
.it-dot-off { background: #64748B; }

/* ---------- Page header ---------- */
.it-header { display:flex; justify-content:space-between; align-items:flex-end; gap:20px; flex-wrap:wrap; margin: 2px 0 18px 0; }
.it-title { font-size: 1.65rem; font-weight: 700; letter-spacing: -0.025em; color: var(--it-text); line-height:1.2; margin:0; }
.it-subtitle { color: var(--it-muted); font-size: .92rem; margin-top: 5px; max-width: 760px; }
.it-header-pills { display:flex; gap:8px; flex-wrap:wrap; align-items:center; }

/* ---------- Panels (bordered containers) ---------- */
[data-testid="stVerticalBlockBorderWrapper"] {
  background: var(--it-panel); border: 1px solid var(--it-border) !important;
  border-radius: 14px; box-shadow: var(--it-shadow);
}
.it-panel-head { display:flex; justify-content:space-between; align-items:flex-start; gap:12px; margin-bottom: 10px; }
.it-panel-title { font-size: 1rem; font-weight: 650; color: var(--it-text); letter-spacing:-0.01em; }
.it-panel-sub { font-size: .8rem; color: var(--it-muted); margin-top: 2px; }
.it-tag {
  font-size: .68rem; font-weight: 600; color: var(--it-muted); background: #F1F5F9;
  border: 1px solid var(--it-border); border-radius: 6px; padding: 2px 8px; white-space: nowrap;
  font-family: ui-monospace, SFMono-Regular, Menlo, Consolas, monospace;
}
.it-section-title { font-size: .72rem; font-weight: 700; letter-spacing: .09em; text-transform: uppercase; color: var(--it-muted); margin: 20px 0 10px 2px; }

/* ---------- KPI cards ---------- */
.it-kpi {
  background: var(--it-panel); border: 1px solid var(--it-border); border-radius: 14px;
  padding: 16px 18px; box-shadow: var(--it-shadow); min-height: 124px;
  border-top: 3px solid var(--kpi-accent, var(--it-green-2));
}
.it-kpi-top { display:flex; justify-content:space-between; align-items:center; }
.it-kpi-label { font-size: .78rem; font-weight: 600; color: var(--it-muted); }
.it-kpi-icon { width:32px; height:32px; border-radius:9px; display:grid; place-items:center; background: var(--kpi-soft, var(--it-green-soft)); color: var(--kpi-accent, var(--it-green)); }
.it-kpi-value { font-size: 1.9rem; font-weight: 700; color: var(--it-text); letter-spacing: -0.03em; margin-top: 8px; line-height: 1.1; }
.it-kpi-value.it-kpi-value-sm { font-size: 1.25rem; padding-top: 6px; }
.it-kpi-sub { font-size: .76rem; color: var(--it-muted); margin-top: 6px; min-height: 1em; }
.it-tone-green  { --kpi-accent:#059669; --kpi-soft:#ECFDF5; }
.it-tone-blue   { --kpi-accent:#3E7BD1; --kpi-soft:#EFF6FF; }
.it-tone-violet { --kpi-accent:#8B6BC4; --kpi-soft:#F5F3FF; }
.it-tone-amber  { --kpi-accent:#B45309; --kpi-soft:#FFFBEB; }
.it-tone-red    { --kpi-accent:#B91C1C; --kpi-soft:#FEF2F2; }
.it-tone-slate  { --kpi-accent:#475569; --kpi-soft:#F1F5F9; }

/* ---------- Badges ---------- */
.it-badge { display:inline-flex; align-items:center; gap:5px; font-size:.72rem; font-weight:600; padding: 3px 10px; border-radius: 999px; border:1px solid transparent; white-space:nowrap; }
.it-badge-success { color:#047857; background:#ECFDF5; border-color:#A7F3D0; }
.it-badge-warning { color:#92400E; background:#FFFBEB; border-color:#FDE68A; }
.it-badge-danger  { color:#991B1B; background:#FEF2F2; border-color:#FECACA; }
.it-badge-info    { color:#1E40AF; background:#EFF6FF; border-color:#BFDBFE; }
.it-badge-neutral { color:#475569; background:#F1F5F9; border-color:#E2E8F0; }
.it-badge-env { color:#1F7A58; background:#E8F6F0; border-color:#BFE6D6; }
.it-badge-soc { color:#2C5CA8; background:#EAF1FB; border-color:#C5D7F2; }
.it-badge-gov { color:#6A4AA6; background:#F2EEFA; border-color:#DACCF0; }

/* ---------- Status / ring cards ---------- */
.it-ring-wrap { display:flex; align-items:center; gap:22px; }
.it-ring { width:112px; height:112px; border-radius:50%; flex:none; display:grid; place-items:center;
  background: conic-gradient(var(--it-green-2) calc(var(--p) * 1%), #E5E9F0 0); }
.it-ring-inner { width:84px; height:84px; border-radius:50%; background:#fff; display:grid; place-items:center; }
.it-ring-inner b { font-size:1.3rem; color: var(--it-text); letter-spacing:-0.02em; }
.it-stat-list { flex:1; }
.it-stat-row { display:flex; justify-content:space-between; font-size:.84rem; padding:5px 0; border-bottom:1px dashed var(--it-border); color: var(--it-text-2); }
.it-stat-row:last-child { border-bottom:0; }
.it-stat-row b { color: var(--it-text); }
.it-status-big { display:flex; align-items:center; gap:10px; margin: 6px 0 8px 0; }
.it-status-text { font-size: 1.15rem; font-weight: 700; color: var(--it-text); letter-spacing:-0.01em; }
.it-muted { color: var(--it-muted); font-size:.82rem; }

/* ---------- Pillar cards ---------- */
.it-pillar { background:#fff; border:1px solid var(--it-border); border-radius:14px; padding:16px 18px; box-shadow: var(--it-shadow); border-left: 4px solid var(--pc); min-height: 236px; }
.it-pillar-head { display:flex; align-items:center; gap:10px; margin-bottom:8px; }
.it-pillar-icon { width:30px; height:30px; border-radius:9px; display:grid; place-items:center; color:var(--pc); background: color-mix(in srgb, var(--pc) 12%, white); }
.it-pillar-name { font-weight:650; color:var(--it-text); font-size:.98rem; }
.it-pillar-count { font-size:1.6rem; font-weight:700; letter-spacing:-0.03em; color:var(--it-text); }
.it-pillar-count .it-muted { margin-left: 6px; }
.it-pillar-meta { font-size:.76rem; color:var(--it-muted); margin-bottom:8px; }
.it-pillar-li { font-size:.8rem; color: var(--it-text-2); padding:3px 0; display:flex; justify-content:space-between; gap:8px; }
.it-pillar-li span:last-child { color: var(--it-text); font-weight:600; white-space:nowrap; }

/* ---------- Metric cards ---------- */
.it-metric { background:#fff; border:1px solid var(--it-border); border-radius:12px; padding:14px 16px; box-shadow: var(--it-shadow); margin-bottom: 12px; border-top:3px solid var(--pc, var(--it-green-2)); }
.it-metric-name { font-size:.82rem; font-weight:600; color:var(--it-text-2); }
.it-metric-unit { font-size:.72rem; color:var(--it-muted); }
.it-metric-period { display:flex; justify-content:space-between; font-size:.84rem; padding:4px 0; border-bottom:1px dashed var(--it-border); }
.it-metric-period:last-child { border-bottom:0; }
.it-metric-period span:first-child { color: var(--it-muted); }
.it-metric-period b { color: var(--it-text); }

/* ---------- Empty states ---------- */
.it-empty { text-align:center; padding: 34px 20px; background: #fff; border:1px dashed var(--it-border-strong); border-radius:14px; }
.it-empty-icon { width:48px; height:48px; border-radius:14px; background:#F1F5F9; color:#64748B; display:inline-grid; place-items:center; margin-bottom:10px; }
.it-empty-title { font-weight:650; color:var(--it-text); font-size:1rem; }
.it-empty-text { color:var(--it-muted); font-size:.86rem; max-width:520px; margin: 4px auto 0 auto; }
.it-empty-sm { padding: 18px 16px; }

/* ---------- Banner ---------- */
.it-banner { display:flex; gap:12px; align-items:flex-start; padding: 12px 16px; border-radius: 12px; border:1px solid; margin-bottom: 14px; font-size:.88rem; }
.it-banner b { display:block; margin-bottom:2px; }
.it-banner-success { background:#ECFDF5; border-color:#A7F3D0; color:#065F46; }
.it-banner-warning { background:#FFFBEB; border-color:#FDE68A; color:#78350F; }
.it-banner-danger  { background:#FEF2F2; border-color:#FECACA; color:#7F1D1D; }
.it-banner-info    { background:#EFF6FF; border-color:#BFDBFE; color:#1E3A8A; }

/* ---------- Q&A ---------- */
[class*="st-key-qa_hero"] {
  background: linear-gradient(180deg, #F0FDF8 0%, #FFFFFF 70%);
  border: 1px solid #BFE6D6; border-radius: 16px; padding: 20px 22px;
  box-shadow: 0 2px 8px rgba(5,150,105,.08);
}
.it-qa-head { display:flex; align-items:center; gap:12px; margin-bottom: 4px; }
.it-qa-icon { width:42px; height:42px; border-radius:12px; display:grid; place-items:center; color:#fff; background: linear-gradient(135deg,#10B981,#047857); }
.it-qa-title { font-size: 1.25rem; font-weight: 700; letter-spacing:-0.02em; color: var(--it-text); }
.it-qa-sub { font-size:.85rem; color: var(--it-muted); margin-bottom: 12px; }
[class*="st-key-qa_hero"] textarea { font-size: 1rem !important; }
.it-answer-q { font-size: 1.02rem; font-weight: 650; color: var(--it-text); margin-bottom: 8px; }
.it-answer-label { font-size:.68rem; font-weight:700; letter-spacing:.09em; text-transform:uppercase; color:var(--it-muted); margin: 6px 0 4px 0; }
[class*="st-key-answer_ok_"]   { border-left: 4px solid var(--it-green-2) !important; }
[class*="st-key-answer_none_"] { border-left: 4px solid #D97706 !important; }
[class*="st-key-answer_warn_"] { border-left: 4px solid #94A3B8 !important; }
.it-source-chip { display:inline-flex; align-items:center; gap:6px; font-size:.78rem; background:#F1F5F9; border:1px solid var(--it-border); color: var(--it-text-2); border-radius:8px; padding:4px 10px; margin: 0 6px 6px 0; }
.it-ref { display:flex; gap:8px; align-items:flex-start; font-size:.84rem; color: var(--it-text-2); padding: 6px 0; border-bottom:1px dashed var(--it-border); }
.it-ref:last-child { border-bottom:0; }
.it-passage { background:#F8FAFC; border:1px solid var(--it-border); border-radius:10px; padding:10px 12px; margin-bottom:8px; }
.it-passage-ref { font-size:.74rem; font-weight:650; color: var(--it-green); margin-bottom:4px; }
.it-passage-text { font-size:.8rem; color: var(--it-text-2); font-family: ui-monospace, SFMono-Regular, Menlo, Consolas, monospace; line-height:1.5; }

/* ---------- Queue ---------- */
.it-file { display:flex; align-items:center; gap:12px; padding: 9px 12px; border:1px solid var(--it-border); border-radius:10px; background:#fff; }
.it-file-icon { width:34px; height:34px; border-radius:9px; display:grid; place-items:center; background:#F1F5F9; color:#475569; flex:none; }
.it-file-name { font-size:.86rem; font-weight:600; color: var(--it-text); word-break: break-all; }
.it-file-meta { font-size:.74rem; color: var(--it-muted); }
.it-file-main { flex:1; min-width:0; }

/* ---------- Tables ---------- */
.it-table-wrap { overflow-x:auto; border:1px solid var(--it-border); border-radius:12px; background:#fff; }
table.it-table { width:100%; border-collapse: collapse; font-size:.84rem; }
table.it-table th { text-align:left; font-size:.7rem; letter-spacing:.06em; text-transform:uppercase; color: var(--it-muted); background:#F8FAFC; padding: 10px 14px; border-bottom:1px solid var(--it-border); font-weight:650; white-space:nowrap; }
table.it-table td { padding: 10px 14px; border-bottom:1px solid #EEF2F6; color: var(--it-text-2); vertical-align: top; }
table.it-table tr:last-child td { border-bottom:0; }
[data-testid="stDataFrame"] { border:1px solid var(--it-border); border-radius:12px; overflow:hidden; }

/* ---------- Timeline ---------- */
.it-timeline { position:relative; padding-left: 4px; }
.it-tl-item { position:relative; display:flex; gap:14px; padding-bottom: 16px; }
.it-tl-item:not(:last-child)::before { content:""; position:absolute; left:15px; top:32px; bottom:-2px; width:2px; background: var(--it-border); }
.it-tl-dot { width:32px; height:32px; border-radius:50%; display:grid; place-items:center; flex:none; border:2px solid; background:#fff; z-index:1; }
.it-tl-success .it-tl-dot { color:#059669; border-color:#10B981; background:#ECFDF5; }
.it-tl-danger .it-tl-dot { color:#B91C1C; border-color:#EF4444; background:#FEF2F2; }
.it-tl-warning .it-tl-dot { color:#B45309; border-color:#F59E0B; background:#FFFBEB; }
.it-tl-neutral .it-tl-dot, .it-tl-info .it-tl-dot { color:#64748B; border-color:#CBD5E1; background:#F8FAFC; }
.it-tl-body { flex:1; min-width:0; padding-top:3px; }
.it-tl-title { display:flex; gap:10px; align-items:center; flex-wrap:wrap; font-weight:650; color:var(--it-text); font-size:.92rem; }
.it-tl-msg { font-size:.82rem; color: var(--it-text-2); margin-top:3px; }
.it-tl-meta { font-size:.72rem; color: var(--it-muted); margin-top:2px; }

/* ---------- Tabs / inputs / buttons / expanders ---------- */
.stTabs [data-baseweb="tab-list"] { gap: 4px; border-bottom: 1px solid var(--it-border); }
.stTabs [data-baseweb="tab"] { height: 42px; padding: 0 14px; font-weight: 600; color: var(--it-muted); }
.stTabs [aria-selected="true"] { color: var(--it-green); }
.stTabs [data-baseweb="tab-highlight"] { background-color: var(--it-green-2); height: 3px; }

div[data-baseweb="input"] > div, div[data-baseweb="textarea"] > div, div[data-baseweb="select"] > div {
  background:#fff; border-color: var(--it-border-strong); border-radius: 10px;
}
.stButton > button, .stDownloadButton > button {
  border-radius: 10px; font-weight: 600; min-height: 2.6rem; border: 1px solid var(--it-border-strong);
  background:#fff; color: var(--it-text); transition: all .12s ease;
}
.stButton > button:hover, .stDownloadButton > button:hover { border-color: var(--it-green-2); color: var(--it-green); }
.stButton > button[kind="primary"], .stDownloadButton > button[kind="primary"],
button[data-testid="stBaseButton-primary"] {
  background: var(--it-green); border-color: var(--it-green); color:#fff;
}
.stButton > button[kind="primary"]:hover, button[data-testid="stBaseButton-primary"]:hover {
  background:#047857; border-color:#047857; color:#fff;
}
.stButton > button:disabled { opacity:.5; }

[data-testid="stFileUploaderDropzone"] {
  background:#F8FFFC; border: 2px dashed #86D5B6; border-radius: 14px; padding: 22px;
}
[data-testid="stFileUploaderDropzone"]:hover { background:#F0FDF8; border-color: var(--it-green-2); }

[data-testid="stExpander"] { background:#fff; border:1px solid var(--it-border); border-radius: 12px; }
[data-testid="stAlert"] { border-radius: 12px; }
[data-testid="stStatusWidget"] { border-radius: 12px; }

/* Report preview typography */
[class*="st-key-it_report_preview"] [data-testid="stMarkdownContainer"] h1 { font-size:1.55rem; margin: .4rem 0 .8rem 0; }
[class*="st-key-it_report_preview"] [data-testid="stMarkdownContainer"] h2 { font-size:1.2rem; margin: 1.4rem 0 .5rem 0; padding-bottom:.3rem; border-bottom:1px solid var(--it-border); }
[class*="st-key-it_report_preview"] [data-testid="stMarkdownContainer"] h3 { font-size:1rem; margin: 1rem 0 .4rem 0; }

@media (max-width: 900px) {
  .block-container { padding: 1rem 1rem 2rem 1rem; }
  .it-title { font-size: 1.35rem; }
  .it-ring-wrap { flex-direction: column; align-items: flex-start; }
}
</style>
"""


def inject_theme() -> None:
    st.markdown(CSS, unsafe_allow_html=True)
