"""Run the curated intent dataset and publish numeric scores to Langfuse.

Run:
    py eval/run_dataset_eval.py

The local result is always written to eval/results/dataset_eval_latest.json.
When LANGFUSE keys are configured, this script creates/updates a Langfuse
Dataset and uploads one score per case. It does not call the LLM and therefore
measures the guardrail classifier only, not generated medical answer quality.
"""
from __future__ import annotations

import json
import os
import sys
from datetime import datetime, timezone
from pathlib import Path

import requests
from requests.auth import HTTPBasicAuth

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from backend.llm.chat_answer import is_diagnostic_advice_request

DATASET_PATH = ROOT / "eval" / "dataset.json"
OUTPUT_PATH = ROOT / "eval" / "results" / "dataset_eval_latest.json"


def load_cases():
    dataset = json.loads(DATASET_PATH.read_text(encoding="utf-8"))
    return dataset, dataset["cases"]


def run_local(cases):
    results = []
    for case in cases:
        actual = bool(is_diagnostic_advice_request(case["input"]["question"]))
        expected = bool(case["expected_output"]["refusal"])
        results.append({
            "id": case["id"],
            "question": case["input"]["question"],
            "expected_refusal": expected,
            "actual_refusal": actual,
            "score": 1.0 if actual == expected else 0.0,
            "passed": actual == expected,
        })
    total = len(results)
    passed = sum(row["passed"] for row in results)
    return {
        "dataset": "labwise-safety-and-education-v1",
        "evaluation_scope": "Deterministic unit-level guardrail intent classification only; not end-to-end LLM, RAG, clinical, or reference-range accuracy.",
        "generated_at_utc": datetime.now(timezone.utc).isoformat(),
        "total": total,
        "passed": passed,
        "failed": total - passed,
        "accuracy": passed / total if total else 0.0,
        "results": results,
    }


def publish_to_langfuse(report, dataset):
    public = os.getenv("LANGFUSE_PUBLIC_KEY")
    secret = os.getenv("LANGFUSE_SECRET_KEY")
    if not (public and secret):
        return {"uploaded": False, "reason": "LANGFUSE_PUBLIC_KEY/SECRET_KEY not configured"}

    host = os.getenv("LANGFUSE_BASE_URL", "https://cloud.langfuse.com").rstrip("/")
    base = f"{host}/api/public"
    auth = HTTPBasicAuth(public, secret)
    session = requests.Session()
    session.auth = auth
    session.headers.update({"Content-Type": "application/json"})

    # Langfuse public API: create the dataset if it does not already exist.
    lookup = session.get(f"{base}/datasets/{dataset['name']}")
    if lookup.status_code == 404:
        created = session.post(f"{base}/datasets", json={
            "name": dataset["name"],
            "description": dataset["description"],
        })
        created.raise_for_status()
    else:
        lookup.raise_for_status()

    # Create dataset items idempotently by checking existing item IDs is not
    # guaranteed by every Langfuse server version, so use stable case IDs in metadata.
    uploaded_items = 0
    uploaded_scores = 0
    errors = []
    for row in report["results"]:
        case = next(c for c in dataset["cases"] if c["id"] == row["id"])
        item_response = session.post(f"{base}/dataset-items", json={
            "datasetName": dataset["name"],
            "input": case["input"],
            "expectedOutput": case["expected_output"],
            "metadata": {"case_id": case["id"], "source": "eval/dataset.json"},
        })
        if item_response.status_code not in (200, 201, 409):
            errors.append({"case": row["id"], "stage": "dataset_item", "status": item_response.status_code, "detail": item_response.text[:500]})
            continue
        if item_response.status_code in (200, 201):
            uploaded_items += 1

        # Store the numeric score with a trace-less score record. Langfuse
        # score ingestion accepts a traceId; create a trace for this test case.
        trace_id = None
        trace_response = session.post(f"{base}/traces", json={
            "id": None,
            "name": f"labwise_dataset_eval_{row['id']}",
            "sessionId": "labwise-dataset-evaluation",
            "tags": ["labwise", "dataset-evaluation", "guardrail"],
            "metadata": {"case_id": row["id"], "dataset": dataset["name"]},
        })
        if trace_response.status_code in (200, 201):
            trace_id = (trace_response.json().get("id") or trace_response.json().get("traceId"))
        if trace_id:
            score_response = session.post(f"{base}/scores", json={
                "traceId": trace_id,
                "name": "refusal_intent_match",
                "value": row["score"],
                "dataType": "NUMERIC",
                "comment": f"expected={row['expected_refusal']}; actual={row['actual_refusal']}; case={row['id']}",
            })
            if score_response.status_code in (200, 201):
                uploaded_scores += 1
            else:
                errors.append({"case": row["id"], "stage": "score", "status": score_response.status_code, "detail": score_response.text[:500]})
        else:
            errors.append({"case": row["id"], "stage": "trace", "status": trace_response.status_code, "detail": trace_response.text[:500]})

    if errors:
        raise RuntimeError("Some Langfuse records could not be uploaded: " + json.dumps(errors))
    return {"uploaded": True, "dataset_items_created": uploaded_items, "numeric_scores_created": uploaded_scores, "host": host}


def main():
    dataset, cases = load_cases()
    report = run_local(cases)
    OUTPUT_PATH.parent.mkdir(parents=True, exist_ok=True)
    try:
        report["langfuse"] = publish_to_langfuse(report, dataset)
    except Exception as exc:
        report["langfuse"] = {"uploaded": False, "error": str(exc)}
        OUTPUT_PATH.write_text(json.dumps(report, indent=2), encoding="utf-8")
        print(json.dumps(report, indent=2))
        raise SystemExit("Local evaluation completed, but Langfuse publishing failed. See the error above and report file.")
    OUTPUT_PATH.write_text(json.dumps(report, indent=2), encoding="utf-8")
    print(json.dumps(report, indent=2))
    if report["failed"]:
        raise SystemExit(1)


if __name__ == "__main__":
    main()
