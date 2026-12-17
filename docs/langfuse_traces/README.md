# Langfuse Trace Evidence

This folder documents observability evidence from the real LabWise application and its evaluation workflow.

## Available screenshots

The repository's [`docs/screenshots/`](../screenshots/) folder contains the application and observability screenshots, including:

- `langfuse.png` — Langfuse dashboard view.
- `tree_hierarchy.png` — trace/span hierarchy.
- `generation.png` — generation details and usage information where available.

Only use screenshots captured from your own Langfuse project. Before committing new evidence, remove patient names, dates of birth, report values, PDF contents, chat text, API keys, and other personal or secret information. Do not fabricate screenshots or claim that unavailable before/after trace IDs exist.

## Evaluation commands

Run both guardrail evaluations from the repository root:

```powershell
py eval/run_eval.py
py eval/run_dataset_eval.py
```

- `eval/run_eval.py` runs the 20-case local deterministic refusal-guardrail test.
- `eval/run_dataset_eval.py` runs the curated 15-case intent dataset, writes `eval/results/dataset_eval_latest.json`, and publishes dataset items and numeric scores to Langfuse when credentials are configured.

The final user-confirmed results are 20/20 for the local test and 15/15 for the curated dataset test. Both evaluate the phrase-based intent classifier only; neither measures medical accuracy, RAG quality, or end-to-end LLM answer quality.

See [the evaluation summary](evaluation_summary.md) and [the failure-to-fix report](../../eval/failure_case.md) for scope and interpretation.
