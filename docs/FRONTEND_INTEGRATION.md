# Impactree frontend redesign — integration guide

## What this is
A replacement Streamlit frontend. The backend (agents/, extraction/, rag/,
calculations/, compliance/, database/) is **not modified**. All backend access
goes through one file, `frontend/backend_bridge.py`.

## Changed / new files
| Path | Status |
|---|---|
| `frontend/app.py` | **REPLACED** (back up the old one first) |
| `frontend/ui_config.py, ui_theme.py, ui_state.py, esg_data.py, backend_bridge.py` | new |
| `frontend/components/{common,sidebar,header,metric_cards,charts,tables}.py` | new |
| `frontend/views/{dashboard,document_analysis,esg_analytics,compliance,agent_monitoring,reports}.py` | new |
| `.streamlit/config.toml` | new (theme; project root) |
| `tests/frontend/*` | new, optional (needs `pip install pytest`) |

`views/` is deliberately not called `pages/`: Streamlit auto-registers any
`pages/` folder next to the entry script and would add duplicate sidebar items.

## Install (Windows PowerShell)
```powershell
cd D:\impactree-esg-platform
.\venv\Scripts\Activate.ps1
Copy-Item frontend\app.py frontend\app_old_backup.py      # keep the old UI
# extract the ZIP over the project root (merge folders), then:
python -m streamlit run frontend/app.py
```
No new dependencies. Altair ships with Streamlit and is already in your
`requirements.txt`; Plotly is not used. Run from the project root so
`.streamlit/config.toml` is picked up.

## Optional tests (frontend only, no Ollama needed)
```powershell
python -m pip install pytest
python -m pytest tests/frontend -q
```
They use stub `agents.esg_workflow` / `rag` modules in a temp directory.

## Backend contracts used
| Frontend need | Backend source |
|---|---|
| Run analysis | `agents.esg_workflow.run_esg_workflow(document_paths: list[str], question: str = "") -> dict` |
| Follow-up Q&A | `rag.qa_engine.answer_question(question, collection_name=rag.retriever.COLLECTION_NAME)` — same call the RAG node makes |
| Markdown fallback | `agents.report_generator.format_markdown_report(report)` (only if the saved file is missing) |
| KPIs | `extraction_results`, `evidence_records`, `calculation_results.summary.successful`, `conflict_results.summary.conflicts` |
| Completeness | `compliance_results.summary.disclosure_completeness_percent` + `total_expected_metrics / disclosed_metrics / missing_disclosures / items_requiring_review` |
| Charts | `calculation_results.calculations[*]` (GHG totals use `inputs.scope_1/scope_2`), `evidence_records`, `esg_classification[file].categories`, `conflict_results.summary` |
| Monitoring | `plan[*].agent/status`, `workflow_trace[*].agent/event/message/timestamp`, `verification_results`, `errors` |
| Reports | `report_generation_results.files.json_path/markdown_path`, `report` |

## Findings about the original frontend
* It read `source["sheet_name"]`, `["page_number"]` etc. The verification code
  reads `sheet/page/table/row/paragraph`. The new frontend accepts both spellings.
* Uploaded files vanished when navigating between pages (widget cleanup). Files
  are now held in a session queue.

## Assumptions (files not in the ZIP)
`planner`, `evidence_extractor`, `conflict_detector`, `compliance_checker`,
`retriever`, `workflow_state`, the screenshot and the sample JSON were not in
the ZIP. Fields only those files define are read defensively:
* `compliance_results.disclosed / missing / review_required` are shown generically
  (known keys: `metric`, `reason`; other keys are flattened into columns).
* `conflict_results.comparisons` uses `status` and `requires_review` only.
* Evidence records have no known ESG-category field, so Environmental / Social /
  Governance grouping of evidence is done in the frontend by metric-name keywords
  (clearly captioned). If a record carries `esg_category`/`category`/`pillar`, that wins.

## Known limitations
* Run only verified in a sandbox with stub backend; not run against Ollama/ChromaDB.
* The workflow call is blocking; there is no live per-agent progress.
* The RAG collection persists across runs (backend behaviour), so follow-up
  answers may also cite documents from earlier runs.
* "Expected metrics" lists only items the compliance result returns.
* Sidebar nav CSS targets Streamlit 1.65 markup (`data-testid="stRadioOption"`).
