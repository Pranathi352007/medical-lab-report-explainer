# Langfuse Trace Evidence

This folder stores screenshots captured from the **real LabWise Langfuse project** after running the application.

## Capture these views

1. **Request trace** — a trace created after uploading a report or sending a chatbot question.
2. **RAG retrieval span** — the `labwise_rag_retrieval` span, showing retrieval metadata such as top-k, returned chunk count, and source names.
3. **LLM generation** — the `labwise_chat_generation` or `labwise_report_explanation_generation` generation observation, including model and token usage when Ollama returns token counters.
4. **Safety refusal** — a request that is refused by the diagnostic-advice guardrail, with its safety-refusal tag if the tag is visible in the Langfuse UI.

Save genuine screenshots in this directory with clear names, for example:

- `request_trace.png`
- `rag_retrieval.png`
- `llm_generation.png`
- `safety_refusal.png`

Do not include patient names, dates of birth, report values, PDF contents, chat text, API keys, or other personal/secret information in screenshots. The tracing helper is intended to record operation metadata rather than report or prompt content; still inspect screenshots before committing them.

## Evaluation report

Run the deterministic safety-guardrail evaluation from the repository root:

```powershell
py eval/run_eval.py
```

The script writes:

- `eval/results/latest_eval.json`
- `eval/results/latest_eval.md`

The script currently evaluates the phrase-based diagnostic-refusal detector only. Its pass rate must not be described as overall medical accuracy, RAG quality, or LLM answer quality.

See [the evaluation summary](evaluation_summary.md) for the evidence checklist and interpretation.
