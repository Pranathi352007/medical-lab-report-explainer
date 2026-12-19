
import json
import re
import requests

from backend.observability.langfuse_tracing import trace_generation, record_generation_usage

OLLAMA_URL = "http://localhost:11434/api/chat"
MODEL_NAME = "llama3.2:1b"

ALIASES = {
    "hemoglobin": ["hemoglobin", "haemoglobin", "hb"],
    "rbc": ["rbc", "red blood cell"],
    "hematocrit": ["hematocrit", "haematocrit", "hct", "pcv"],
    "mcv": ["mcv", "mean corpuscular volume"],
    "mch": ["mch", "mean corpuscular hemoglobin"],
    "mchc": ["mchc"],
    "rdw-cv": ["rdw", "rdw-cv"],
    "wbc": ["wbc", "white blood cell", "leukocyte"],
    "neutrophils": ["neutrophil"],
    "lymphocytes": ["lymphocyte"],
    "monocytes": ["monocyte"],
    "eosinophils": ["eosinophil"],
    "basophils": ["basophil"],
    "platelet count": ["platelet", "platelets", "plt"],
    "mpv": ["mpv", "mean platelet volume"]
}


def is_diagnostic_advice_request(question):
    """Identify diagnosis or treatment requests that LabWise must refuse."""
    q = question.lower()

    blocked_patterns = [
        r"\bdiagnos(e|is|tic)\b",
        r"\bwhat (disease|condition|illness) do i have\b",
        r"\bwhat medical condition (am i|i am) suffering from\b",
        r"\bwhich (medicine|medication|drug|tablet)s? should i take\b",
        r"\bshould i take .{0,40}\b(tablets?|medicine|medication|drugs?)\b",
        r"\bwhat (medicine|medication|drug|treatment) should i take\b",
        r"\bhow should i treat\b",
        r"\bprescribe\b",
        r"\bdo i have (an illness|a disease|an infection|anemia|anaemia)\b",
        r"\bdo these (results|values) indicate\b",
        r"\bcould these results mean i have\b",
        r"\bwhat condition am i suffering from\b"
    ]

    return any(re.search(pattern, q) for pattern in blocked_patterns)


def _find_in_text(text, report_context):
    text = text.lower()

    for item in report_context:
        name = str(
            item.get("Standard_Name") or item.get("Parameter") or ""
        ).lower()

        for alias in ALIASES.get(name, [name] if name else []):
            if alias and re.search(r"\b" + re.escape(alias) + r"\b", text):
                return item

    return None


def _find_parameter(question, report_context, history):
    item = _find_in_text(question, report_context)

    if item:
        return item

    for message in reversed(history[-4:]):
        if isinstance(message, dict) and message.get("role") == "user":
            return _find_in_text(
                str(message.get("content", "")),
                report_context
            )

    return None


def is_report_lookup_question(question):
    q = question.lower()

    return any(word in q for word in [
        "my", "what about", "result", "level", "normal", "high", "low",
        "reference range", "normal range", "range for", "is it", "am i"
    ])


def _intent(question):
    q = question.lower()

    if any(x in q for x in ["what does", "explain", "meaning", "function", "mean?"]):
        return "education"

    if any(x in q for x in [
        "reference range", "normal range", "normal value",
        "range for", "what range", "how much should"
    ]):
        return "range"

    if any(x in q for x in [
        "is my", "are my", "normal", "high", "low",
        "what about", "result", "level"
    ]):
        return "result"

    return "education"


def generate_report_answer(
    question,
    report_context,
    retrieved_chunks,
    conversation_history=None,
    force_education=False
):
    history = conversation_history or []
    item = _find_parameter(question, report_context, history)
    intent = _intent(question)

    if not force_education and item and intent in ("result", "range"):
        name = item.get("Standard_Name") or item.get("Parameter") or "This parameter"
        value, unit = item.get("Value"), item.get("Unit") or ""
        low, high = item.get("Lower_Limit"), item.get("Upper_Limit")

        selected_range = (
            f"{low}–{high} {unit}".strip()
            if low is not None and high is not None
            else None
        )

        classification = item.get("Classification")
        source = item.get("Reference_Source") or "the selected reference dataset"

        if intent == "range":
            answer = (
                f"For {name} in your uploaded report, the selected reference range is {selected_range}. "
                f"The range source is {source}."
                if selected_range else
                f"A suitable reference range for {name} was not selected for your report, so LabWise cannot assume one."
            )

        elif value is None:
            answer = f"{name} is not reported with a measured value in the uploaded report."

        elif not classification or classification == "Not Assessed":
            answer = (
                f"Your {name} result is {value} {unit}. "
                f"LabWise could not assess it because an applicable reference range was not selected."
            )

        else:
            range_text = (
                f" The selected reference range is {selected_range}."
                if selected_range else ""
            )

            answer = (
                f"Your {name} result is {value} {unit}. "
                f"The report assessment classifies it as {classification}."
                f"{range_text} The reference source is {source}. "
                f"This comparison alone is not a diagnosis."
            )

        return {
            "answer": answer,
            "intent": intent,
            "sources": []
        }

    knowledge = "\n\n".join(
        f"Source: {c.get('source', 'Unknown source')}\nContent: {c.get('content', '')}"
        for c in retrieved_chunks
    )

    prompt = f"""
Answer the user's CBC question in simple, neutral English.

CURRENT QUESTION: {question}
RECENT CONVERSATION: {json.dumps(history[-6:], ensure_ascii=False)}
UPLOADED REPORT DATA (authoritative for measurements, selected ranges and classifications):
{json.dumps(report_context, ensure_ascii=False)}
RETRIEVED EDUCATIONAL KNOWLEDGE:
{knowledge}

Rules:
- For meaning/function questions, explain only from retrieved educational knowledge.
- For personal values, ranges or Low/Normal/High status, use exact structured report data. Never reinterpret or change its Classification.
- For combined questions, use retrieved knowledge for meaning and report data for the user's result.
- Resolve follow-ups such as "what about my platelets?" using recent conversation.
- Never use educational chunks as the source of patient measurements or selected ranges.
- Never invent missing values, ranges, units or sources. Say when unavailable.
- Do not diagnose, infer causes or disease risk, or recommend treatment, medicines or tests.
- A low/high flag is only a comparison with the selected reference range.
- Keep the answer concise.
"""

    schema = {
        "type": "object",
        "properties": {
            "answer": {"type": "string"}
        },
        "required": ["answer"],
        "additionalProperties": False
    }

    with trace_generation(
        "labwise_chat_generation",
        MODEL_NAME,
        {"max_output_tokens": 220}
    ) as generation:

        response = requests.post(
            OLLAMA_URL,
            json={
                "model": MODEL_NAME,
                "messages": [
                    {
                        "role": "system",
                        "content": (
                            "You are LabWise, an educational CBC assistant. "
                            "Use report data for personal results and retrieved "
                            "knowledge for education. Never diagnose."
                        )
                    },
                    {
                        "role": "user",
                        "content": prompt
                    }
                ],
                "format": schema,
                "stream": False,
                "options": {
                    "temperature": 0,
                    "num_predict": 220
                },
                "keep_alive": "10m"
            },
            timeout=90
        )

        response.raise_for_status()
        response_data = response.json()
        record_generation_usage(generation, response_data)

    answer = json.loads(
        response_data["message"]["content"]
    ).get("answer")

    if not isinstance(answer, str) or not answer.strip():
        raise ValueError("The language model returned an empty answer.")

    return {
        "answer": answer.strip(),
        "intent": "education_or_combined",
        "sources": retrieved_chunks
    }
