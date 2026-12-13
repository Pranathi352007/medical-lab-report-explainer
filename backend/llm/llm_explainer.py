import requests

from backend.rag.retriever import retrieve_information


OLLAMA_URL = "http://localhost:11434/api/chat"
MODEL_NAME = "llama3.2:1b"


def generate_explanation(patient_result, retrieved_chunks):
    context = "\n\n".join(
        f"Source: {chunk['source']}\nInformation: {chunk['content']}"
        for chunk in retrieved_chunks
    )

    prompt = f"""
You explain CBC laboratory results in simple, neutral English.

PATIENT RESULT (provided by the application; do not alter it):
{patient_result}

RETRIEVED KNOWLEDGE:
{context}

Rules:
- Treat the supplied value, unit, reference range and classification as fixed data. Never recalculate or change them.
- Describe Low as below the selected reference range, Normal as within it, and High as above it.
- Explain what the parameter measures only using the retrieved knowledge.
- Do not infer a disease, cause, prognosis, or clinical significance not explicitly supported by the retrieved knowledge.
- Do not recommend medicines, supplements, tests, or treatments.
- Do not invent missing values or reference ranges. If the range is unavailable, say so.
- If the retrieved knowledge does not explain the parameter adequately, state that the knowledge base has limited information.
- This is educational information, not a diagnosis.

Use these short headings:
What this parameter measures:
Your result:
Explanation:
Important note:

Keep the answer concise and easy to understand.
"""

    response = requests.post(
        OLLAMA_URL,
        json={
            "model": MODEL_NAME,
            "messages": [
                {
                    "role": "system",
                    "content": "Use only the supplied report data and retrieved educational context. Follow all safety rules in the user prompt."
                },
                {"role": "user", "content": prompt}
            ],
            "stream": False
        },
        timeout=120
    )
    response.raise_for_status()
    result = response.json()
    return result["message"]["content"].strip()


def explain_patient_result(patient_result, retrieved_chunks=None):
    if retrieved_chunks is None:
        parameter = patient_result["Parameter"]
        query = f"What is {parameter} and what does it measure or do?"
        retrieved_chunks = retrieve_information(query, top_k=2)

    if not retrieved_chunks:
        return "A simple-English explanation could not be generated because relevant educational information was not found."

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
