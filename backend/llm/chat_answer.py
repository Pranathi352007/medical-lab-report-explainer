import json

import requests


OLLAMA_URL = "http://localhost:11434/api/chat"
MODEL_NAME = "llama3.2:1b"


def generate_report_answer(question, report_context, retrieved_chunks):
    report_text = json.dumps(report_context, ensure_ascii=False)
    knowledge_text = "\n\n".join(
        f"Source: {chunk.get('source', 'Unknown source')}\n"
        f"Content: {chunk.get('content', '')}"
        for chunk in retrieved_chunks
    )

    schema = {
        "type": "object",
        "properties": {"answer": {"type": "string"}},
        "required": ["answer"],
        "additionalProperties": False
    }

    prompt = f"""
Answer the user's question about a CBC report in simple, neutral English.

USER QUESTION:
{question}

UPLOADED REPORT DATA (treat as the only source of this user's measurements):
{report_text}

RETRIEVED EDUCATIONAL KNOWLEDGE:
{knowledge_text}

Rules:
- Answer only what the user asked.
- Use report values, units, reference ranges, and classifications exactly as supplied.
- Explain medical terms using retrieved educational knowledge only.
- Never invent measurements, reference ranges, or missing information.
- Do not diagnose, estimate disease risk, infer causes, or recommend medicines, supplements, tests, or treatment.
- If the report does not contain the requested value, say it is not reported in the uploaded report.
- If the retrieved knowledge does not support an explanation, say the knowledge base does not contain enough information.
- A low/high flag is only a comparison with the selected reference range; do not interpret it as a diagnosis.
- Encourage the user to discuss personal medical concerns with a qualified healthcare professional.
- Keep the answer concise and understandable.
"""

    response = requests.post(
        OLLAMA_URL,
        json={
            "model": MODEL_NAME,
            "messages": [
                {
                    "role": "system",
                    "content": (
                        "You are LabWise, an educational CBC report assistant. "
                        "Never diagnose or provide treatment advice. Follow the JSON schema."
                    )
                },
                {"role": "user", "content": prompt}
            ],
            "format": schema,
            "stream": False,
            "options": {"temperature": 0, "num_predict": 450}
        },
        timeout=180
    )
    response.raise_for_status()
    parsed = json.loads(response.json()["message"]["content"])
    answer = parsed.get("answer")

    if not isinstance(answer, str) or not answer.strip():
        raise ValueError("The language model returned an empty answer.")

    return answer.strip()
