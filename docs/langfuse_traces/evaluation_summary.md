# LabWise — Langfuse Trace & Evaluation Proof Summary

This document tracks the repeatable local guardrail evaluation and the real trace evidence captured from the running application.

## 1. Deterministic refusal-guardrail evaluation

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

This is a deterministic test of the phrase-based `is_diagnostic_advice_request` function. It is not an end-to-end clinical, RAG, reference-classification, or LLM-quality evaluation. Re-run the script to regenerate the reports for the current code version.

## 2. Langfuse trace evidence to capture

Add genuine screenshots from the running LabWise application to this folder:

| Evidence | Screenshot file | What it should demonstrate |
|---|---|---|
| Request-level trace | `request_trace.png` | Backend request, session ID and child operations |
| RAG retrieval | `rag_retrieval.png` | Retrieval span, top-k, returned chunk count and source metadata |
| LLM generation | `llm_generation.png` | Ollama generation observation, model, duration and token usage when available |
| Safety refusal | `safety_refusal.png` | A refused diagnostic request and the safety-refusal tag, if visible |

Screenshots have not been fabricated or included. Capture them from your own Langfuse project and review them for private information before committing.

## 3. Current instrumentation scope

The backend includes request-level tracing and spans for PDF text extraction, CBC parameter extraction, reference classification and RAG retrieval, plus generation observations for Ollama calls. Session IDs are propagated from the `X-Session-ID` request header. Token counts are attached when Ollama returns `prompt_eval_count` and `eval_count`.

The custom tracing implementation is not the Langfuse `CallbackHandler` integration named in the assignment rubric. Confirm with the evaluator whether custom SDK spans satisfy the requirement, or add the callback-based integration if it is mandatory.

## 4. Rubric items still requiring evidence

The assignment asks for a Langfuse Dataset run over 10–15 queries with programmatic scores, and a documented failure-to-fix with a before/after trace comparison.

- The current 20-case local script is not a Langfuse Dataset run.
- No Langfuse Dataset score is claimed here.
- Complete [`eval/failure_case.md`](../../eval/failure_case.md) only after documenting a real observed and fixed issue.
- Add actual trace screenshots to this folder after verifying the traces in Langfuse.

## 5. Limitations

- Phrase matching can miss paraphrased or indirect diagnosis/treatment requests.
- A 100% pass rate on the current test set does not prove complete safety coverage.
- Token usage is available only when Ollama supplies the token counters.
- The retriever expects an existing local ChromaDB collection named `cbc_medical_knowledge`.
- Trace screenshots show recorded operations; they do not prove medical correctness or RAG answer quality.
