import json
import re

import requests

from backend.rag.retriever import retrieve_information


OLLAMA_URL = "http://localhost:11434/api/chat"
MODEL_NAME = "llama3.2:1b"


def generate_batch_explanations(explanation_items):
    """
    Generate explanations for multiple CBC parameters in one Ollama request.
    Each item must contain a patient_result dictionary and retrieved_chunks list.
    Returns a dictionary mapping each item's integer index to its explanation text.
    """
    if not explanation_items:
        return {}

    parameters = []
    for index, item in enumerate(explanation_items):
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
- Keep each explanation short and easy to understand.
- Do not combine information from different parameters.

Return valid JSON only, in exactly this structure:
{{
  "explanations": [
    {{"index": 0, "text": "explanation for item 0"}}
  ]
}}

Include one entry for every input index. Do not include Markdown fences.

INPUT PARAMETERS:
{json.dumps(parameters, ensure_ascii=False)}
"""

    response = requests.post(
        OLLAMA_URL,
        json={
            "model": MODEL_NAME,
            "messages": [
                {
                    "role": "system",
                    "content": (
                        "You are an educational CBC explainer. Use only the supplied "
                        "data and retrieved context. Return the requested JSON only."
                    )
                },
                {"role": "user", "content": prompt}
            ],
            "format": "json",
            "stream": False,
            "options": {"temperature": 0.2, "num_predict": 1600}
        },
        timeout=240
    )
    response.raise_for_status()
    response_text = response.json()["message"]["content"].strip()

    try:
        parsed = json.loads(response_text)
    except json.JSONDecodeError:
        match = re.search(r"\{.*\}", response_text, flags=re.DOTALL)
        if not match:
            raise ValueError("Ollama returned an invalid JSON response.")
        parsed = json.loads(match.group(0))

    explanations = {}
    for entry in parsed.get("explanations", []):
        index = entry.get("index")
        explanation = entry.get("text")
        if isinstance(index, int) and 0 <= index < len(explanation_items):
            if isinstance(explanation, str) and explanation.strip():
                explanations[index] = explanation.strip()

    if len(explanations) != len(explanation_items):
        missing = sorted(set(range(len(explanation_items))) - set(explanations))
        raise ValueError(f"Ollama did not return explanations for all parameters. Missing indexes: {missing}")

    return explanations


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
