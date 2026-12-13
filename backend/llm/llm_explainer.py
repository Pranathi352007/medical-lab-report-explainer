
import requests

from backend.rag.retriever import retrieve_information


OLLAMA_URL = "http://localhost:11434/api/chat"
MODEL_NAME = "llama3.2:1b"


def generate_explanation(patient_result, retrieved_chunks):

    context = ""

    for chunk in retrieved_chunks:
        context += (
            f"Source: {chunk['source']}\n"
            f"Information: {chunk['content']}\n\n"
        )

    prompt = f"""
You are a medical laboratory report explanation assistant.

Your task is to explain the supplied CBC result in simple English.

PATIENT RESULT:
{patient_result}

RETRIEVED MEDICAL INFORMATION:
{context}

STRICT RULES:

1. Treat the supplied Classification as final.
2. Never change or contradict the supplied Classification.
3. If Classification is Low, say the result is below the selected reference range.
4. If Classification is Normal, say the result is within the selected reference range.
5. If Classification is High, say the result is above the selected reference range.
6. Explain the parameter using the retrieved medical information.
7. Do not introduce medical facts that are absent from the retrieved information.
8. Do not make a diagnosis or recommend medicines or treatments.
9. Do not claim that a result is normal when its classification is Low or High.
10. Do not make claims about age or sex applicability unless explicitly supplied and verified.
11. If retrieved information is insufficient, clearly mention that.
12. Do not invent missing patient values or reference ranges.

FORMAT YOUR RESPONSE:

Parameter:
Patient Value:
Reference Range:
Classification:

What does this parameter measure?
Explain the result:
Important Note:

Keep the explanation simple, accurate and concise.
"""

    response = requests.post(
        OLLAMA_URL,
        json={
            "model": MODEL_NAME,
            "messages": [
                {
                    "role": "user",
                    "content": prompt
                }
            ],
            "stream": False
        },
        timeout=120
    )

    response.raise_for_status()

    result = response.json()

    return result["message"]["content"]


def explain_patient_result(patient_result):

    parameter = patient_result["Parameter"]

    query = (
        f"What is {parameter} "
        "and what is its function?"
    )

    retrieved_chunks = retrieve_information(
        query,
        top_k=2
    )

    if not retrieved_chunks:
        return (
            "Medical information could not be retrieved "
            "for this parameter."
        )

    explanation = generate_explanation(
        patient_result,
        retrieved_chunks
    )

    return explanation


if __name__ == "__main__":

    patient_result = {
        "Parameter": "Hemoglobin",
        "Value": 11.2,
        "Unit": "g/dL",
        "Reference_Range": "12.0 - 16.5 g/dL",
        "Classification": "Low"
    }

    print("\nRETRIEVING MEDICAL INFORMATION\n")

    query = (
        f"What is {patient_result['Parameter']} "
        "and what is its function?"
    )

    retrieved_chunks = retrieve_information(
        query,
        top_k=2
    )

    for chunk in retrieved_chunks:
        print("Source:", chunk["source"])
        print("Content:", chunk["content"])
        print("Distance:", chunk["distance"])
        print()

    if not retrieved_chunks:
        print("No relevant medical information was retrieved.")

    else:
        print("\nGENERATING MEDICAL EXPLANATION\n")

        explanation = explain_patient_result(patient_result)

        print(explanation)
