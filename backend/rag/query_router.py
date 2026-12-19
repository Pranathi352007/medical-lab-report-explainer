"""Query routing for report-grounded answers; does not modify PDF extraction."""
import re
from functools import lru_cache

from backend.parameter_matching.fuzzy_matching import load_alias_dictionary
from backend.rag.query_normalization import normalize_query


@lru_cache(maxsize=1)
def aliases():
    df = load_alias_dictionary()
    return [(str(r.Alias).lower(), str(r.Standard_Name))
            for r in df.dropna(subset=["Alias", "Standard_Name"]).itertuples()]


def find_names(question, report):
    """Match longest aliases first, retaining every distinct requested parameter."""
    names = {str(x.get("Standard_Name") or x.get("Parameter") or "").lower():
             str(x.get("Standard_Name") or x.get("Parameter") or "") for x in report}
    candidates = list(aliases()) + [(n, n) for n in names if n]
    hits = []
    for alias, name in candidates:
        if not alias:
            continue
        for m in re.finditer(r"(?<!\w)" + re.escape(alias) + r"(?!\w)", question.lower()):
            hits.append((m.start(), m.end(), name))
    hits.sort(key=lambda h: (-(h[1]-h[0]), h[0]))
    occupied, chosen = [], []
    for start, end, name in hits:
        if any(start < e and end > s for s, e in occupied):
            continue
        occupied.append((start, end))
        if name.lower() not in [n.lower() for _, n in chosen]:
            chosen.append((start, name))
    return [name for _, name in sorted(chosen)]


def plan_query(question, report, history):
    q = normalize_query(question)
    names = find_names(q, report)
    lower = q.lower()
    summary = bool(re.search(r"\b(summarize|summarise|summary|overview|overall)\b", lower))
    abnormal = bool(re.search(r"\b(abnormal|out of range|outside.*range)\b", lower))
    personal = bool(re.search(r"\b(my|mine|report|result|results|level|levels)\b", lower))
    compare = bool(re.search(r"\b(normal|high|low|range|compare|classification)\b", lower))
    educational = bool(re.search(r"\b(what is|what are|function|meaning|mean|does|explain|why)\b", lower))
    if not names and re.search(r"\b(it|that|those|second|first)\b", lower) and not summary:
        for msg in reversed(history):
            if msg.get("role") == "user":
                previous = find_names(normalize_query(str(msg.get("content", ""))), report)
                if previous:
                    if "second" in lower:
                        names = previous[1:2]
                    elif "first" in lower:
                        names = previous[:1]
                    else:
                        names = previous
                    break
    if summary:
        intent = "summary"
    elif abnormal and not names:
        intent = "abnormal"
    elif names and (personal or compare):
        intent = "combined" if educational else "result"
    else:
        intent = "education"
    return {"question": q, "names": names, "intent": intent}


def result_line(item):
    name = item.get("Standard_Name") or item.get("Parameter") or "Parameter"
    if item.get("Value") is None:
        return f"{name}: not reported."
    value = f"{item['Value']} {item.get('Unit') or ''}".strip()
    low, high = item.get("Lower_Limit"), item.get("Upper_Limit")
    bounds = f"{low}–{high} {item.get('Unit') or ''}".strip() if low is not None and high is not None else "not available"
    status = item.get("Classification") or "Not assessed"
    return f"{name}: {value}; classification: {status}; selected range: {bounds}."


def answer_query(question, report, history, retrieve, generate):
    plan = plan_query(question, report, history)
    intent, names = plan["intent"], plan["names"]
    by_name = {str(x.get("Standard_Name") or x.get("Parameter") or "").lower(): x for x in report
               if x.get("Final_Status", "Accepted") == "Accepted"}
    selected = [by_name[n.lower()] for n in names if n.lower() in by_name]
    missing = [n for n in names if n.lower() not in by_name]
    if intent in ("summary", "abnormal", "result"):
        rows = list(by_name.values()) if intent in ("summary", "abnormal") else selected
        if intent == "abnormal":
            rows = [x for x in rows if x.get("Classification") in ("High", "Low")]
        lines = [result_line(x) for x in rows]
        if missing:
            lines.append("Not found in the report: " + ", ".join(missing) + ".")
        if not lines:
            lines = ["No matching assessed results were found."]
        return {"answer": "\n".join(lines) + "\nThis is a reference comparison, not a diagnosis.",
                "intent": intent, "sources": [], "retrieval_status": "report_only"}
    chunks = []
    queries = [f"{n} medical meaning and reference range" for n in names] or [plan["question"]]
    for query in queries:
        for chunk in retrieve(query, top_k=2):
            if chunk not in chunks:
                chunks.append(chunk)
    if not chunks:
        return {"answer": "No relevant medical reference information was found.",
                "intent": intent, "sources": [], "retrieval_status": "no_relevant_information"}
    # Force the generation path for education/combined questions, not the single-result shortcut.
    result = generate(plan["question"], selected if names else [], chunks, history, force_education=True)
    if missing:
        result["answer"] += " Not found in the report: " + ", ".join(missing) + "."
    result["intent"] = intent
    result["retrieval_status"] = "retrieved"
    return result
