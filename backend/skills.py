"""Load the same phrase dictionary as the portable browser demo once per worker."""
import json
import re
import unicodedata
from pathlib import Path

DATA = Path(__file__).resolve().parents[1] / "data"
RULES = json.loads((DATA / "rules.json").read_text(encoding="utf-8"))
STOP = frozenset(RULES["stop"])
TOKEN = re.compile(r"\.?[^\W_]+(?:\.[^\W_]+)*(?:\+\+|#)?")


def tokenize(text: str) -> list[str]:
    return TOKEN.findall(unicodedata.normalize("NFKC", text))


def key(term: str) -> str:
    return " ".join(tokenize(term)).lower()


def build_index():
    roles = json.loads((DATA / "skills_brain.json").read_text(encoding="utf-8"))
    aliases = {key(term): label for label, names in RULES["families"].items()
               for term in [label, *names]}
    canonical = {term: aliases.get(key(term), term[0].upper() + term[1:])
                 for skills in roles.values() for term in skills}
    occupations = {title: frozenset(canonical[s] for s in terms)
                   for title, terms in roles.items()}
    phrases = {key(s): label for s, label in canonical.items() if s not in RULES["ignored"]}
    phrases.update(aliases)
    phrases["go"] = "Go"
    root = {}
    for phrase, label in phrases.items():
        parts = phrase.split()
        if not 1 <= len(parts) <= 15:
            continue
        node = root
        for word in parts:
            node = node.setdefault(word, {})
        node[None] = label
    return root, occupations


INDEX, OCCUPATIONS = build_index()


def extract(text: str) -> set[str]:
    """Prefer the longest complete phrase and preserve case for ambiguous names."""
    tokens = tokenize(text)
    result = set()
    i = 0
    while i < len(tokens):
        node, best, end = INDEX, None, i
        for j in range(i, len(tokens)):
            node = node.get(tokens[j].lower())
            if not node:
                break
            if None in node:
                best, end = node[None], j
        if best and (best not in {"C", "R", "Go"} or tokens[i] == best):
            result.add(best)
            i = end
        i += 1
    return result


def closest_role(skills: set[str]) -> tuple[str, float]:
    title, highest = "", 0.0
    for name, terms in OCCUPATIONS.items():
        common = len(skills & terms)
        if common < 4:
            continue
        similarity = common / (len(skills) * len(terms)) ** 0.5
        if similarity >= 0.5 and similarity > highest:
            title, highest = name, similarity
    return title, highest
