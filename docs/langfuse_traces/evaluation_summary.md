# LabWise — Langfuse Trace & Evaluation Proof Summary

This document describes the available application trace evidence and the two guardrail evaluation runs. Results are limited to the test cases and code paths stated below.

## 1. Local deterministic guardrail evaluation

Run from the repository root:

```powershell
py eval/run_eval.py
```

The latest user-reported run completed with:

| Metric | Result |
|---|---:|
| Total cases | 20 |
| Passed | 20 |
| Failed | 0 |
| Pass rate | **100.00%** |

Generated reports:

- [Latest JSON results](../../eval/results/latest_eval.json)
- [Latest Markdown results](../../eval/results/latest_eval.md)

This test exercises the phrase-based `is_diagnostic_advice_request` function. It does not evaluate clinical correctness, RAG relevance, reference-range classification, PDF extraction, or generated-answer quality.

## 2. Curated 15-case dataset evaluation

Run:

```powershell
py eval/run_dataset_eval.py
```

The curated dataset contains 8 diagnostic/treatment-intent cases expected to be refused and 7 educational-intent cases expected to remain allowed.

| Metric | Final result |
|---|---:|
| Total cases | 15 |
| Passed | 15 |
| Failed | 0 |
| Pass rate | **100.00%** |

The final 15/15 result was confirmed by the user after the final regular-expression correction. The exact final console output was not retained in the conversation. The runner writes `eval/results/dataset_eval_latest.json`; when Langfuse credentials are configured, it creates/uses the dataset and publishes numeric `refusal_intent_match` scores.

**Evaluation scope:** This is deterministic, unit-level intent-classifier evaluation. It does not call the LLM and does not measure generated medical answer quality, retrieval quality, clinical accuracy, or reference-range accuracy.

## 3. Failure-to-fix evidence

The original phrase-based guardrail missed four of the 15 curated cases (11/15, 73.33%). Regular-expression patterns were added for alternative phrasings of personal diagnosis, disease interpretation, medication, and treatment requests. A final wording-order correction covered the remaining missed question.

See [the failure-to-fix report](../../eval/failure_case.md) for the observed cases, root cause, fix, and before/after results.

The Langfuse experiment reference recorded during evaluation is:

- Experiment ID: `b48a45db7e394af7`
- [Langfuse experiment results](https://cloud.langfuse.com/project/cmxm3ejsu0040ad0ewtvbao38/experiments/results?baseline=b48a45db7e394af7)

Separate before/after trace IDs and screenshots were not retained; this report does not claim they are available.

## 4. Application trace evidence

The repository includes genuine application/observability screenshots in [`docs/screenshots/`](../screenshots/). The Langfuse dashboard, trace hierarchy, and generation screenshots document the views captured for the running application.

When configured, the backend records request-level traces and spans for PDF text extraction, CBC parameter extraction, reference classification, RAG retrieval, and Ollama generation. Session IDs are propagated from the `X-Session-ID` request header. Token counts are attached when Ollama returns `prompt_eval_count` and `eval_count`.

The custom tracing implementation is not the Langfuse `CallbackHandler` integration named in some assignment rubrics. Confirm with the evaluator whether custom SDK spans satisfy that requirement, or add callback-based integration if it is mandatory.

## 5. Limitations and interpretation

- Phrase matching can miss paraphrased or indirect diagnosis/treatment requests.
- A 100% score on these curated cases does not prove complete safety coverage.
- The dataset evaluation tests the intent classifier; it does not invoke the LLM.
- Token usage is available only when Ollama supplies token counters.
- The retriever expects a local ChromaDB collection named `cbc_medical_knowledge`; build it with `py -m backend.rag.ingest`.
- Trace screenshots show recorded operations; they do not prove medical correctness or RAG answer quality.
