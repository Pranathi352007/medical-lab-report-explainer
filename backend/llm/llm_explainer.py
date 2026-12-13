import json

import requests

from backend.rag.retriever import retrieve_information
from backend.observability.langfuse_tracing import trace_generation, record_generation_usage


OLLAMA_URL = "http://localhost:11434/api/chat"
MODEL_NAME = "llama3.2:1b"
BATCH_SIZE = 5


def _generate_one_batch(batch_items):
    parameters = []
    for index, item in enumerate(batch_items):
        patient_result = item["patient_result"]
        context = "\n\n".join(
            f"Source: {chunk.get('source', 'Unknown source')}\n"
            f"Information: {chunk.get('content', '')}"
            for chunk in item["retrieved_chunks"]
        )
        parameters.append({
            "index": index,
            "patient_result": patient_result,
            "retrieved_knowledge": context
        })

    schema = {
        "type": "object",
        "properties": {
            "explanations": {
                "type": "array",
                "items": {
                    "type": "object",
                    "properties": {
                        "index": {"type": "integer"},
                        "text": {"type": "string"}
                    },
                    "required": ["index", "text"],
                    "additionalProperties": False
                }
            }
        },
        "required": ["explanations"],
        "additionalProperties": False
    }

    prompt = f"""
You explain CBC laboratory results in simple, neutral English.

For EACH supplied parameter, write a concise explanation using only that parameter's
patient result and retrieved knowledge. Keep the supplied value, unit, reference
range, and classification exactly as given. Never calculate or change them.

Rules:
- Explain what the parameter measures only when supported by its retrieved knowledge.
- Describe Low as below the selected reference range, Normal as within it, and High as above it.
- Do not infer a disease, cause, prognosis, or clinical significance.
- Do not recommend medicines, supplements, tests, or treatments.
- Do not invent missing values or reference ranges.
- If the retrieved knowledge is inadequate, say the knowledge base has limited information.
- Educational information only; this is not a diagnosis.
- Keep each explanation short: one or two sentences.
- Do not combine information from different parameters.
- Return one explanation for every input index.

INPUT PARAMETERS:
{json.dumps(parameters, ensure_ascii=False)}
"""

    with trace_generation("labwise_report_explanation_generation", MODEL_NAME, {"batch_size": len(batch_items), "max_output_tokens": 420}) as generation:
        response = requests.post(
            OLLAMA_URL,
            json={
                "model": MODEL_NAME,
                "messages": [
                    {
                        "role": "system",
                        "content": (
                            "You are an educational CBC explainer. Use only the supplied "
                            "data and retrieved context. Follow the required JSON schema."
                        )
                    },
                    {"role": "user", "content": prompt}
                ],
                "format": schema,
                "stream": False,
                "options": {"temperature": 0, "num_predict": 420},
                "keep_alive": "10m"
            },
            timeout=150
        )
        response.raise_for_status()
        response_data = response.json()
        record_generation_usage(generation, response_data)
    response_text = response_data["message"]["content"].strip()
    parsed = json.loads(response_text)

    explanations = {}
    for entry in parsed.get("explanations", []):
        index = entry.get("index")
        explanation = entry.get("text")
        if isinstance(index, int) and 0 <= index < len(batch_items):
            if isinstance(explanation, str) and explanation.strip():
                explanations[index] = explanation.strip()

    if len(explanations) != len(batch_items):
        missing = sorted(set(range(len(batch_items))) - set(explanations))
        raise ValueError(
            f"Ollama did not return explanations for all parameters. Missing indexes: {missing}"
        )

    return explanations


def generate_batch_explanations(explanation_items):
    """
    Generate short CBC explanations in small batches using Ollama's JSON schema mode.
    Returns a dictionary mapping each original item index to its explanation text.
    """
    if not explanation_items:
        return {}

    all_explanations = {}
    for start in range(0, len(explanation_items), BATCH_SIZE):
        batch = explanation_items[start:start + BATCH_SIZE]
        batch_explanations = _generate_one_batch(batch)
        for batch_index, explanation in batch_explanations.items():
            all_explanations[start + batch_index] = explanation

    return all_explanations


def generate_explanation(patient_result, retrieved_chunks):
    explanations = generate_batch_explanations([{
        "patient_result": patient_result,
        "retrieved_chunks": retrieved_chunks
    }])
    return explanations[0]


def explain_patient_result(patient_result, retrieved_chunks=None):
    if retrieved_chunks is None:
        parameter = patient_result["Parameter"]
        query = f"What is {parameter} and what does it measure or do?"
        retrieved_chunks = retrieve_information(query, top_k=2)

    if not retrieved_chunks:
        return (
            "A simple-English explanation could not be generated because "
            "relevant educational information was not found."
        )

    return generate_explanation(patient_result, retrieved_chunks)


if __name__ == "__main__":
    patient_result = {
        "Parameter": "Hemoglobin",
        "Value": 11.2,
        "Unit": "g/dL",
        "Reference_Range": "12.0 - 16.5 g/dL",
        "Classification": "Low"
    }
    print(explain_patient_result(patient_result))
