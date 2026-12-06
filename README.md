# Impactree ESG Sustainability Intelligence Platform

An AI-assisted ESG document analysis platform that extracts
sustainability evidence from PDF, DOCX, XLSX, and XLSM files; classifies
ESG information; calculates selected indicators; retrieves source-aware
evidence; checks configured disclosure completeness; and generates JSON
and Markdown reports.

> **Project status:** Working local MVP tested with sample ESG
> documents. This is not a certified ESG assurance, audit, or
> regulatory-compliance system.

## Overview

The platform uses a LangGraph-coordinated workflow and locally hosted
Ollama models to support ESG document review. It combines deterministic
Python extraction and calculations with embedding-based retrieval and a
local language-model fallback.

## Key Features

-   PDF extraction with OCR fallback for scanned pages using Tesseract.
-   DOCX paragraph and table extraction.
-   XLSX and XLSM spreadsheet extraction.
-   ESG classification into Environmental, Social, Governance, or
    Unclassified categories.
-   Metric evidence extraction with available source details such as
    filename, page, sheet, table, and row.
-   Conflict detection that considers reporting periods, units, and
    reporting context.
-   Deterministic calculations for selected ESG indicators.
-   RAG indexing and retrieval using Ollama embeddings and ChromaDB.
-   Verification of selected evidence, calculations, conflicts, and
    retrieval references.
-   Configured ESG disclosure completeness assessment.
-   Streamlit dashboard with analysis, analytics, compliance,
    monitoring, and report pages.
-   AI-powered ESG question answering: users can ask natural-language
    questions about uploaded documents and receive evidence-backed answers.
-   Answers include source document names and available evidence references.
-   JSON and Markdown report generation.


### AI-Powered ESG Question Answering
- Accepts natural-language questions about uploaded ESG documents.
- Retrieves relevant evidence using ChromaDB.
- Uses deterministic extraction for tabular questions.
- Uses the local Llama 3.2 model for narrative questions.
- Displays answers with source documents and evidence references.
- Provides an appropriate response when relevant evidence is unavailable.





## System Workflow

```mermaid
flowchart TD
    A[User] --> B[Streamlit Dashboard]
    B --> C[Document Upload]
    C --> D[LangGraph Workflow]
    D --> E[Planner]
    E --> F[Orchestrator]
    F --> G[Document Extraction]
    G --> H[ESG Mapping]
    H --> I[Evidence Extraction]
    I --> J[Conflict Detection]
    J --> K[ESG Calculations]
    K --> L[RAG Retrieval]
    L --> M[Verification]
    M --> N[Compliance Assessment]
    N --> O[Report Generation]
    O --> P[JSON and Markdown Reports]
    P --> B
```

The workflow coordinates nine planned processing tasks, from document extraction through report generation.



## Agents and Components

  -----------------------------------------------------------------------
  Agent / Component                   Responsibility
  ----------------------------------- -----------------------------------
  Planner                             Creates the ordered workflow plan
                                      and validates document inputs.

  Orchestrator                        Initializes and coordinates the
                                      LangGraph workflow.

  Document Extraction                 Extracts content from PDF, DOCX,
                                      XLSX, and XLSM files.

  ESG Mapping                         Classifies extracted text into ESG
                                      categories.

  Evidence Extraction                 Identifies supported metric values,
                                      periods, units, and source details.

  Conflict Detection                  Compares evidence while considering
                                      reporting context and units.

  Calculation                         Performs deterministic calculations
                                      on supported ESG indicators.

  RAG                                 Indexes and retrieves document
                                      evidence using embeddings and
                                      ChromaDB.

  Verification                        Checks evidence, calculations,
                                      conflicts, and retrieval
                                      references.

  Compliance                          Evaluates disclosure completeness
                                      against configured expected
                                      metrics.

  Report Generation                   Produces structured JSON and
                                      Markdown reports.
  -----------------------------------------------------------------------

**Implementation scope:** These are the components in the current
working pipeline. Separate autonomous web-search, web-scraping, and
research agents from the broader assignment scope are not implemented in
this MVP.

## Technology Stack

  Area                     Technology
  ------------------------ -------------------------------
  Programming language     Python 3.10
  Dashboard                Streamlit
  Workflow orchestration   LangGraph
  Local language model     Ollama -- `llama3.2:3b`
  Embedding model          Ollama -- `nomic-embed-text`
  Vector database          ChromaDB
  PDF extraction           PyMuPDF
  DOCX extraction          python-docx
  Excel extraction         openpyxl
  OCR                      Tesseract OCR and pytesseract
  Data processing          pandas
  Backend foundation       FastAPI


## Project Structure

```text
impactree-esg-platform/
│
├── agents/
│   ├── workflow_state.py
│   ├── planner.py
│   ├── orchestrator.py
│   ├── specialist_agents.py
│   ├── esg_mapper.py
│   ├── evidence_extractor.py
│   ├── conflict_detector.py
│   └── esg_workflow.py
│
├── calculations/
│   └── esg_calculator.py
│
├── compliance/
│   └── compliance_checker.py
│
├── extraction/
│   ├── document_processor.py
│   ├── pdf_extractor.py
│   ├── docx_extractor.py
│   ├── excel_extractor.py
│   └── text_normalizer.py
│
├── rag/
│   ├── chunking.py
│   ├── embeddings.py
│   ├── vector_store.py
│   ├── retriever.py
│   └── qa_engine.py
│
├── frontend/
│   └── app.py
│
├── data/
│   ├── uploads/
│   ├── processed/
│   ├── reports/
│   └── chroma_db/
│
├── tests/
│   ├── test_workflow.py
│   ├── test_report_generator.py
│   ├── test_compliance_checker.py
│   └── Additional test modules
│
├── main.py
├── create_scanned_pdf.py
├── inspect_docx_structure.py
├── inspect_pdf_text.py
│
├── test_chunking.py
├── test_conflict_detector.py
├── test_document_processor.py
├── test_docx_evidence.py
├── test_docx_extractor.py
├── test_embeddings.py
├── test_esg_calculator.py
├── test_esg_calculator_validation.py
├── test_esg_mapper.py
├── test_evidence_extractor.py
├── test_excel_extractor.py
├── test_pdf_evidence.py
├── test_pdf_extractor.py
├── test_qa_engine.py
├── test_rag_lineage.py
├── test_real_evidence_conflicts.py
├── test_regex_patterns.py
├── test_retriever.py
├── test_text_normalizer.py
│
└── README.md
```

The `venv/` and `__pycache__/` directories are excluded from the documented project structure because they are environment-generated files.

Runtime data is stored under `data/`. ChromaDB persists its vector store in `data/chroma_db/`, and generated reports are saved in `data/reports/`.


## Prerequisites

-   Windows 10 or later (commands below use PowerShell).
-   Python 3.10.
-   Git.
-   Ollama installed and running.
-   Tesseract OCR installed for scanned-PDF OCR.

Pull the local models:

``` powershell
ollama pull llama3.2:3b
ollama pull nomic-embed-text
```

A typical Windows Tesseract installation path is:

``` text
C:\Program Files\Tesseract-OCR
```

Ensure Tesseract is available on the system PATH.

## Installation and Setup



### 1. Clone the repository

```powershell
git clone https://github.com/itzdiwa/impactree-esg-platform.git
cd impactree-esg-platform
```



### 2. Create and activate a virtual environment

``` powershell
py -3.10 -m venv venv
.\venv\Scripts\Activate.ps1
```

If PowerShell blocks activation in the current terminal session:

``` powershell
Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass
.\venv\Scripts\Activate.ps1
```

### 3. Install dependencies

``` powershell
python -m pip install --upgrade pip
python -m pip install streamlit fastapi uvicorn langgraph langchain-ollama ollama chromadb pymupdf python-docx openpyxl pandas pytesseract pillow requests pydantic python-dotenv
```

If the repository contains a maintained `requirements.txt`, use:

``` powershell
python -m pip install -r requirements.txt
```

## Running the Application

From the project root with the virtual environment activated:

``` powershell
python -m streamlit run frontend/app.py
```

Open the local URL printed in the terminal, usually
`http://localhost:8501`.

### Run an ESG analysis

1.  Open **Document Analysis** in the sidebar.
2.  Upload PDF, DOCX, XLSX, or XLSM ESG documents.
3.  Optionally enter a natural-language question about the uploaded
    documents, such as asking for an ESG metric in a reporting year.
4.  Select **Run ESG Analysis** to execute the document-processing and
    RAG workflow.
5.  If a question was entered and relevant evidence is retrieved, review
    the AI-generated answer, source document names, and available
    evidence references in the **Document Analysis** page. Tabular
    questions use deterministic extraction; narrative questions use
    the local Llama 3.2 fallback.
6.  Review Dashboard, ESG Analytics, Compliance, and Agent Monitoring.
7.  Open Reports to preview or download the JSON and Markdown reports.

If relevant evidence is not found, the question-answering component
returns a no-evidence response rather than claiming that the requested
information is present.

### Optional FastAPI entry point

The repository also contains a FastAPI application entry point:

``` powershell
python -m uvicorn main:app --reload
```

The Streamlit dashboard is the primary interface for the demonstrated
workflow. FastAPI runs as a separate backend entry point.

## Sample Results

These are example outputs observed during local testing with the sample
ESG documents, not universal performance benchmarks.

### ESG calculations

  Indicator                            FY2024      FY2025
  ------------------------------- ----------- -----------
  Scope 1 + Scope 2 emissions       145 tCO2e   127 tCO2e
  Women employee representation        40.91%         44%

Additional calculated changes:

  Indicator                                              Result
  --------------------------------------------------- ---------
  Scope 1 + Scope 2 emissions year-over-year change     -12.41%
  Electricity consumption year-over-year change         -10.71%

### Disclosure completeness

  Measure                           Result
  ------------------------------- --------
  Expected metrics                      10
  Disclosed metrics                      9
  Missing disclosures                    1
  Items requiring manual review          0
  Disclosure completeness              90%

The missing item in this sample run was Scope 3 GHG Emissions because
matching evidence was not found in the uploaded documents. A missing
disclosure is an evidence gap in this assessment; it does not, by
itself, establish non-compliance.

### Workflow verification

A sample workflow run completed with verification status
`passed_with_warnings`, reporting 40 passed checks, 2 warnings, and 0
failed checks in the exported trace reviewed during testing. Warnings
included evidence review cases and the absence of structured evidence
from the scanned PDF. Results may vary with different documents and
extraction quality.

## Generated Reports

After a successful workflow run, the application saves:

``` text
data/reports/
├── ESG_Analysis_Report.json
└── ESG_Analysis_Report.md
```

-   **JSON report:** Structured workflow results, calculations,
    compliance assessment, and evidence information.
-   **Markdown report:** Human-readable ESG analysis summary, disclosure
    completeness, evidence lineage, and limitations.

The dashboard's **Reports** page provides download buttons and a
Markdown preview.

## Limitations

-   ESG classification uses heuristic keyword-based logic; confidence
    values are not calibrated model probabilities.
-   Metric extraction is limited to the metrics and document layouts
    currently supported.
-   OCR quality depends on scan clarity, layout, and Tesseract
    recognition.
-   Mixed text-and-image content on the same PDF page may not be fully
    handled by the current page-level OCR fallback.
-   The configured disclosure checklist is a project-defined
    completeness check, not a complete implementation of every ESG
    reporting framework or jurisdictional regulation.
-   Missing evidence does not prove that an organization has failed to
    comply with a regulation.
-   Conflict detection can identify cases requiring review, but human
    interpretation of reporting boundaries and context may still be
    needed.
-   RAG answers should be checked against their cited source documents.
-   Separate autonomous web research, web-search, and web-scraping
    agents described in the broader assignment scope are not implemented
    in this MVP.
-   The platform has been tested locally and is not a
    production-certified ESG assurance system.

## Future Enhancements

-   Add dedicated research, web-search, and web-scraping agents.
-   Expand metric coverage and configurable ESG reporting-framework
    mappings.
-   Improve extraction for complex tables, mixed-content PDFs, and
    additional spreadsheet layouts.
-   Add stronger source-level validation and human-review workflows.
-   Expand evaluation datasets and report extraction accuracy, evidence
    coverage, and questionnaire auto-fill accuracy.
-   Add authentication, access controls, deployment configuration, and
    production monitoring.
-   Improve report export formats and dashboard visualizations.

## Responsible Use

This platform is intended to assist ESG document review and evidence
organization. It should support, not replace, qualified human review,
source verification, or professional regulatory and sustainability
reporting advice.

------------------------------------------------------------------------

**Developed as an ESG Sustainability Intelligence Platform project using
Python, LangGraph, Ollama, ChromaDB, and Streamlit.**
