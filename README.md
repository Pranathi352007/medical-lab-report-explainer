# LabWise — Medical Lab Report & Reference Explainer

## Track and project topic

- **Track:** RAG
- **Topic:** Medical Lab Report & Reference Explainer
- **Orchestration pattern:** Guardrailed Two-Step Extraction + RAG Pipeline
- **Local LLM:** Ollama `llama3.2:1b` (currently configured in the source code)
- **Backend:** FastAPI
- **Frontend:** React + Vite
- **Vector store:** ChromaDB
- **Embedding model:** Sentence Transformers `all-MiniLM-L6-v2`
- **Observability:** Langfuse (optional)

> The project brief recommends an approximately 4B Ollama model. This repository currently uses `llama3.2:1b`, so model size is a known deviation. The configured embedding model is Sentence Transformers `all-MiniLM-L6-v2`, rather than Ollama `nomic-embed-text`. These implementation differences should be considered during evaluation.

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
5. **Reference classification:** Accepted parameters are compared with the selected reference data and classified as Low, Normal, High, or Not Assessed.
6. **Educational retrieval:** The application embeds a query with `all-MiniLM-L6-v2` and retrieves relevant chunks from the ChromaDB collection `cbc_medical_knowledge`.
7. **Explanation generation:** Ollama generates short explanations grounded in structured report data and retrieved educational content.
8. **Chat:** Users can ask follow-up educational questions about the report.
9. **Safety guardrail:** Diagnostic/treatment requests matching the current refusal rules are refused before LLM generation.

### Two-step RAG orchestration

- **Step 1 — Guardrailed extraction and assessment:** Parse the PDF, extract CBC parameters, match them, and compare only the parameters present in the report with applicable reference ranges. Missing measurements are not imputed; absent measurements remain Not Reported/Not Assessed.
- **Step 2 — Reference-grounded explanation:** Retrieve educational context and generate a plain-English explanation. The application does not provide a diagnosis or treatment recommendation.

## Repository layout

```text
backend/                    FastAPI API and processing modules
  pdf_processing/           PDF text and CBC parameter extraction
  parameter_matching/       Alias and unit matching
  reference_classification/ Reference-range classification
  rag/                      ChromaDB ingestion and retrieval
  llm/                      Ollama explanation and chat
  observability/             Optional Langfuse tracing
frontend/                   React + Vite user interface
data/
  medical_knowledge/        Six educational RAG text documents
  cbc_dataset/              De-identified dataset and reference files
  sample_reports/            Sample report and generated analysis outputs
eval/
  dataset.json              15 curated guardrail evaluation cases
  run_eval.py               20-case local deterministic evaluation
  run_dataset_eval.py       15-case dataset evaluation runner
  failure_case.md           Documented failure, fix, and retest
docs/langfuse_traces/       Trace evidence and evaluation summary
docs/screenshots/           Application and observability screenshots
notebooks/                  Data exploration and development notebooks
```

## Application and observability screenshots

The screenshots below document the running LabWise application, its CBC analysis workflow, and Langfuse observability.

| Screenshot | What it demonstrates |
|---|---|
| [Home page](docs/screenshots/home.png) | LabWise landing page and main interface |
| [Chat](docs/screenshots/chat.png) | User question and generated educational response |
| [PDF upload](docs/screenshots/pdf_upload.png) | Sample CBC PDF uploaded to the application |
| [CBC analysis](docs/screenshots/cbc_analysis.png) | Extracted values and reference-range classifications |
| [Langfuse dashboard](docs/screenshots/langfuse.png) | Root traces for chat and report analysis |
| [Trace hierarchy](docs/screenshots/tree_hierarchy.png) | Root trace, RAG retrieval span, and LLM generation |
| [Generation details](docs/screenshots/generation.png) | Generation model and available usage details |
| [Guardrail evaluation](docs/screenshots/evaluation_results.png) | Local 20-case refusal-guardrail test result |

Only use screenshots captured from your own running application. Use de-identified sample reports and hide API keys, patient identifiers, and other sensitive information. Add further evaluation screenshots only when that evaluation has actually been run.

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
| Evaluation | Python deterministic test runners |

## Data and knowledge base

The RAG knowledge base uses **six educational `.txt` documents** stored in `data/medical_knowledge/`. These documents cover CBC concepts and parameter explanations. Patient reports and measurement datasets are not ingested into the RAG knowledge base.

The ChromaDB collection is named `cbc_medical_knowledge` and is persisted under `data/chroma_db`. The local ChromaDB directory is generated data and is excluded from Git. Rebuild it when needed using the ingestion command below.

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

If Ollama is already running as a background service, use the existing service.

### 4. Configure optional Langfuse tracing

Copy `.env.example` to `.env` and add your own Langfuse public and secret keys locally. Never commit `.env` or share secret keys.

The current tracing helper reads environment variables; it does not automatically load the `.env` file. In PowerShell, set the variables in the same terminal used to start the backend:

```powershell
$env:LANGFUSE_PUBLIC_KEY="your_public_key"
$env:LANGFUSE_SECRET_KEY="your_secret_key"
$env:LANGFUSE_BASE_URL="https://cloud.langfuse.com"
```

Langfuse is optional. Without both keys, the application runs with tracing disabled.

### 5. Build the local RAG knowledge base

From the repository root, with the virtual environment activated:

```powershell
py -m backend.rag.ingest
```

This loads the six educational text documents, creates chunks and embeddings, and stores them in the `cbc_medical_knowledge` ChromaDB collection.

To clear and rebuild the collection:

```powershell
py -m backend.rag.ingest --reset
```

The ingestion process does not ingest patient reports or the CBC measurement datasets.

### 6. Start the backend

From the repository root:

```powershell
py -m uvicorn backend.api:app --reload
```

- Backend health check: http://127.0.0.1:8000/health
- Interactive API documentation: http://127.0.0.1:8000/docs

### 7. Start the frontend

Open another terminal:

```powershell
cd frontend
npm install
npm run dev
```

Open the Vite URL printed in the terminal (normally http://localhost:5173).

## Evaluation

Run the evaluation commands from the repository root.

### Local deterministic guardrail evaluation

```powershell
py eval/run_eval.py
```

The latest reported local run:

| Metric | Result |
|---|---:|
| Test cases | 20 |
| Passed | 20 |
| Failed | 0 |
| Pass rate | **100%** |

This 20-case test evaluates the phrase-based diagnostic-refusal intent detector only. It does not measure medical correctness, retrieval relevance, reference-range classification accuracy, or end-to-end LLM quality.

### Curated dataset evaluation

```powershell
py eval/run_dataset_eval.py
```

The curated dataset contains 15 cases: 8 refusal-intent cases and 7 educational-query cases. The final result reported by the project run was **15/15 passed** after a documented phrase-matching failure was fixed.

- [Evaluation dataset](eval/dataset.json)
- [Dataset evaluation runner](eval/run_dataset_eval.py)
- [Failure-to-fix report](eval/failure_case.md)
- [Langfuse evaluation summary](docs/langfuse_traces/evaluation_summary.md)
- [Langfuse trace documentation](docs/langfuse_traces/README.md)

**Evaluation scope:** The local and dataset runners evaluate the intent/refusal classifier; they do not call the LLM for every case and do not establish end-to-end medical safety or clinical accuracy. A 100% result on these test sets does not prove complete safety coverage.

The Langfuse dataset experiment is documented here: [View experiment results](https://cloud.langfuse.com/project/cmxm3ejsu0040ad0ewtvbao38/experiments/results?baseline=b48a45db7e394af7).

## Langfuse observability

When configured, the backend records request-level traces and spans for operations such as PDF text extraction, CBC parameter extraction, reference classification, RAG retrieval, and Ollama generation. Session IDs are accepted through the `X-Session-ID` request header.

The tracing implementation uses the Langfuse SDK and custom tracing helpers. It is **not** a LangChain `CallbackHandler` integration. The code records operation metadata and, where available, Ollama input/output token counters. It is designed not to send PDF contents, patient measurements, or chat message bodies as trace input. Verify the data visible in your own Langfuse project.

See [Langfuse trace evidence instructions](docs/langfuse_traces/README.md) and [evaluation summary](docs/langfuse_traces/evaluation_summary.md).

## Safety, privacy, and limitations

- LabWise is an educational explanation tool, not a medical diagnostic system.
- It does not recommend medicines or treatment.
- The current refusal detector is phrase-based and is not a complete medical safety classifier.
- Missing CBC measurements are not imputed; absent values remain Not Reported/Not Assessed.
- Scanned PDFs need OCR, which is not enabled in the current API.
- Only accepted parameter matches with suitable reference selections are classified.
- The current LLM is `llama3.2:1b`, not the approximately 4B model recommended in the project brief.
- Embeddings currently use `all-MiniLM-L6-v2`, not Ollama `nomic-embed-text`.
- Langfuse tracing uses custom SDK instrumentation rather than the requested LangChain `CallbackHandler`.
- Use de-identified sample data only and never publish patient-identifiable information.

## 10-minute demo video

**Demo video:** _Add your Google Drive video link here after recording._

Set Google Drive access to **Anyone with the link — Viewer**, then replace the placeholder above with the share link.

Suggested video flow: problem statement → architecture → repository walkthrough → RAG ingestion → live PDF upload and chat → evaluation → Langfuse trace walkthrough → failure-to-fix explanation.
