"""Resolve misspelled parameter mentions before chat retrieval."""
import re
from functools import lru_cache

from backend.parameter_matching.fuzzy_matching import load_alias_dictionary, fuzzy_match
from backend.parameter_matching.normalize import normalize_text


@lru_cache(maxsize=1)
def _aliases():
    return load_alias_dictionary()


def normalize_query(question):
    """Replace a confident parameter mention, leaving other text unchanged."""
    aliases = _aliases()
    words = list(re.finditer(r"[A-Za-z]+(?:-[A-Za-z]+)*", question))
    if not words:
        return question
    exact = set(aliases["Normalized_Alias"].dropna())
    # Prefer exact aliases; do not fuzzy-match short words or arbitrary prose.
    if any(normalize_text(m.group()) in exact for m in words):
        return question
    candidates = []
    for m in words:
        word = m.group()
        if len(word) < 6:
            continue
        matches = fuzzy_match(word, aliases)
        if not matches:
            continue
        best = matches[0]
        score = best["Similarity_Score"]
        # Require a high score and a clear lead over other parameters.
        rivals = [r["Similarity_Score"] for r in matches
                  if r["Standard_Name"] != best["Standard_Name"]]
        if score >= 90 and (not rivals or score - max(rivals) >= 5):
            candidates.append((score, m.start(), m.end(), best["Standard_Name"]))
    if not candidates:
        return question
    candidates.sort(reverse=True)
    if len(candidates) > 1 and candidates[0][0] - candidates[1][0] < 5:
        return question
    _, start, end, name = candidates[0]
    return question[:start] + name + question[end:]
