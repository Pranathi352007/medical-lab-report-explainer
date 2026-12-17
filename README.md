# LabWise — Medical Lab Report & Reference Explainer

## Track and project topic

- **Track:** RAG
- **Topic:** Medical Lab Report & Reference Explainer
- **Orchestration pattern:** Guardrailed Two-Step Extraction + RAG Pipeline
- **Local LLM:** Ollama `llama3.2:1b` (the model currently configured in the source code)
- **Backend:** FastAPI
- **Frontend:** React + Vite
- **Vector store:** ChromaDB
- **Embedding model:** Sentence Transformers `all-MiniLM-L6-v2`
- **Observability:** Langfuse (optional)

> The project brief recommends an approximately 4B Ollama model. This repository currently configures `llama3.2:1b`; the model size is a known deviation and should be discussed with the project evaluator or changed only after testing the available hardware.

## Problem statement

CBC reports contain technical parameter names, measured values, units, and reference ranges. LabWise aims to make these reports easier to understand by extracting available CBC values, comparing them with selected reference ranges, retrieving relevant educational information, and generating concise explanations. It is an educational aid, not a diagnostic system.

## Objectives

1. Extract CBC parameters from selectable-text PDF reports.
2. Match extracted parameter names and units to standardized parameter definitions.
3. Compare accepted values with applicable reference ranges.
4. Retrieve educational context from a local ChromaDB knowledge base.
5. Generate plain-English explanations using a locally running Ollama model.
6. Refuse requests for diagnosis, prescriptions, medicines, or treatment recommendations.
7. Trace backend operations using Langfuse when credentials are configured.

## Architecture and workflow

1. **PDF upload:** The React frontend sends a PDF and report details to the FastAPI backend.
2. **Text extraction:** PyMuPDF extracts selectable text. Scanned PDFs are not OCR-enabled.
3. **Parameter extraction:** CBC parameter names, values, and units are extracted.
4. **Parameter matching:** Alias and unit dictionaries are used to identify standardized parameters. Uncertain matches are not treated as accepted values.
5. **Reference classification:** Accepted parameters are compared with the selected reference data and classified as Low, Normal, High, or not assessed.
6. **Educational retrieval:** The application embeds a query with `all-MiniLM-L6-v2` and retrieves relevant chunks from the ChromaDB collection `cbc_medical_knowledge`.
7. **Explanation generation:** Ollama generates short explanations grounded in structured report data and retrieved educational content.
8. **Chat:** Users can ask follow-up educational questions about the report.
9. **Safety guardrail:** Diagnostic/treatment requests matching the current refusal rules are refused before LLM generation.

### Two-step RAG orchestration

- **Step 1 — Guardrailed extraction and assessment:** Parse the PDF, extract CBC parameters, match them, and compare only the parameters present in the report with applicable reference ranges. Missing measurements are not imputed.
- **Step 2 — Reference-grounded explanation:** Retrieve educational context and generate a plain-English explanation. The application does not provide a diagnosis or treatment recommendation.

## Repository layout

```text
backend/                 FastAPI API and processing modules
  pdf_processing/        PDF text and CBC parameter extraction
  parameter_matching/    Alias and unit matching
  reference_classification/ Reference range classification
  rag/                   ChromaDB retrieval
  llm/                   Ollama explanation and chat
  observability/         Optional Langfuse tracing
frontend/                React + Vite user interface
data/                    Local data and ChromaDB persistence location
eval/                    Deterministic guardrail evaluation
  run_eval.py
  results/               Generated JSON and Markdown reports
docs/langfuse_traces/    Trace evidence instructions and screenshots
notebooks/               Data exploration and development notebooks
```

## Application and observability screenshots

The screenshots below document the running LabWise application, its CBC analysis workflow, and Langfuse observability. Replace each image placeholder by uploading your own genuine screenshots to `docs/screenshots/` using the filenames listed below.

| Screenshot | What it demonstrates |
|---|---|
| [01 — Home page](docs/screenshots/01_home.png) | LabWise landing page and main interface |
| [02 — Chat](docs/screenshots/02_chat.png) | User question and generated educational response |
| [03 — PDF upload](docs/screenshots/03_pdf_upload.png) | Sample CBC PDF uploaded to the application |
| [04 — CBC analysis](docs/screenshots/04_cbc_analysis.png) | Extracted values and reference-range classifications |
| [05 — Langfuse dashboard](docs/screenshots/05_langfuse_dashboard.png) | Root traces for chat and report analysis |
| [06 — Trace hierarchy](docs/screenshots/06_trace_hierarchy.png) | Root trace, RAG retrieval span, and LLM generation |
| [07 — Generation details](docs/screenshots/07_generation_details.png) | Generation model and available usage details |
| [08 — Performance metrics](docs/screenshots/08_performance_metrics.png) | Trace/generation duration and token usage, where available |
| [09 — Guardrail evaluation](docs/screenshots/09_evaluation_results.png) | Local 20-case refusal-guardrail test result |

Only add screenshots after capturing them from your own running application. Use de-identified sample reports and hide API keys, patient identifiers, and other sensitive information. Screenshot 10 (Langfuse Dataset evaluation) should be added only if that separate evaluation has actually been run.

See [the screenshot upload guide](docs/screenshots/README.md) for filenames and upload instructions.

## Technology stack

| Layer | Technology |
|---|---|
| Frontend | React, Vite, JavaScript |
| Backend/API | Python, FastAPI, Uvicorn |
| PDF processing | PyMuPDF |
| Parameter matching | RapidFuzz and project alias/unit dictionaries |
| Tabular processing | Pandas, NumPy |
| Vector database | ChromaDB |
| Embeddings | Sentence Transformers, `all-MiniLM-L6-v2` |
| LLM runtime | Ollama, `llama3.2:1b` |
| Observability | Langfuse Python SDK |
| Evaluation | Python deterministic test runner |

## Data and knowledge base

The RAG retriever expects a persistent ChromaDB database at `data/chroma_db` with a collection named `cbc_medical_knowledge`. The embedding model configured in the retriever is `all-MiniLM-L6-v2`.

The ChromaDB directory is intentionally excluded from Git because it is generated local data. Ensure the knowledge base has been created/populated in your environment before using retrieval-dependent explanations. This repository version does not currently expose a documented, reproducible ingestion command; do not assume that installing requirements alone creates the collection.

Use only public/de-identified sample reports for demonstrations. Do not commit real patient reports or identifiable health information.

## Installation and run instructions

### Prerequisites

- Python installed and available through the `py` command on Windows.
- Node.js and npm.
- Ollama installed and running.
- Git.

### 1. Clone the repository

```powershell
git clone https://github.com/Pranathi352007/medical-lab-report-explainer.git
cd medical-lab-report-explainer
```

### 2. Create and activate a Python virtual environment

```powershell
py -m venv venv
.\venv\Scripts\Activate.ps1
py -m pip install --upgrade pip
py -m pip install -r requirements.txt
```

### 3. Pull and start the configured Ollama model

In a separate terminal:

```powershell
ollama pull llama3.2:1b
ollama serve
```

If Ollama is already running as a background service, the `ollama serve` command may report that the port is already in use; use the existing service.

### 4. Configure optional Langfuse tracing

Copy `.env.example` to `.env` and add your own Langfuse public and secret keys locally. Never commit `.env` or share secret keys.

The current tracing helper reads environment variables; it does not automatically load the `.env` file. In PowerShell, set the variables in the same terminal used to start the backend:

```powershell
$env:LANGFUSE_PUBLIC_KEY="your_public_key"
$env:LANGFUSE_SECRET_KEY="your_secret_key"
$env:LANGFUSE_BASE_URL="https://cloud.langfuse.com"
```

Langfuse is optional. Without both keys, the application should run with tracing disabled.

### 5. Ensure the local RAG collection exists

Before using retrieval-dependent features, ensure `data/chroma_db` contains the ChromaDB collection `cbc_medical_knowledge`. The retriever currently opens this existing collection; it does not build or ingest it automatically.

### 6. Start the backend

From the repository root, with the virtual environment activated:

```powershell
py -m uvicorn backend.api:app --reload
```

Backend health check: http://127.0.0.1:8000/health  
Interactive API documentation: http://127.0.0.1:8000/docs

### 7. Start the frontend

Open another terminal:

```powershell
cd frontend
npm install
npm run dev
```

Open the Vite URL printed in the terminal (normally http://localhost:5173).

## Evaluation

Run from the repository root:

```powershell
py eval/run_eval.py
```

The latest confirmed local run reported:

| Metric | Result |
|---|---:|
| Test cases | 20 |
| Passed | 20 |
| Failed | 0 |
| Pass rate | **100.00%** |

Generated reports:

- [JSON report](eval/results/latest_eval.json)
- [Markdown report](eval/results/latest_eval.md)

**Evaluation scope:** These 20 deterministic tests exercise the phrase-based diagnostic-refusal detector only. They do not measure medical correctness, retrieval relevance, reference-range classification accuracy, or end-to-end LLM quality. Phrase matching can miss paraphrased or indirect unsafe requests; 100% on this test set does not prove complete safety coverage.

**Rubric follow-up:** The project brief also asks for a 10–15-query Langfuse Dataset evaluation with programmatic scores and a documented failure/fix. The local 20-case script is not a Langfuse Dataset run. That additional evaluation and its score evidence remain to be completed and documented.

## Langfuse observability

When configured, the backend records request-level traces and spans for PDF text extraction, CBC parameter extraction, reference classification, RAG retrieval, and Ollama generation. Session IDs are accepted through the `X-Session-ID` request header.

The tracing code records operation metadata and, where available, Ollama input/output token counters. It is designed not to send PDF contents, patient measurements, or chat message bodies as trace input. Inspect your own Langfuse project to confirm the data visible in your deployment.

See [Langfuse trace evidence instructions](docs/langfuse_traces/README.md) and [evaluation summary](docs/langfuse_traces/evaluation_summary.md). Add genuine, privacy-reviewed screenshots after capturing them from your own Langfuse project.

## Safety, privacy, and limitations

- LabWise is for educational explanation and is not a medical diagnostic tool.
- It does not recommend medicines or treatment.
- The current refusal detector is phrase-based and is not a complete medical safety classifier.
- Missing CBC measurements are not imputed; absent values remain unreported/not assessed.
- Scanned PDFs need OCR, which is not enabled in the current API.
- The local ChromaDB collection must be prepared separately.
- The current LLM model is `llama3.2:1b`, not the approximately 4B model recommended in the assignment brief.
- Use de-identified sample data only and never publish patient-identifiable information.

## 10-minute demo video

**Demo video:** _Add your Google Drive video link here after recording._

Set Google Drive access to **Anyone with the link — Viewer**, then replace the placeholder above with the share link.

Suggested video flow: problem statement → architecture → repository walkthrough → live PDF upload and chat → evaluation → Langfuse trace walkthrough → genuine failure-to-fix explanation.
