import re
import spacy
from spacy.matcher import PhraseMatcher
from utils.brain_loader import ALL_SKILLS

try:
    nlp = spacy.load("en_core_web_sm")
except (OSError, IOError):
    nlp = spacy.blank("en")

matcher = PhraseMatcher(nlp.vocab, attr="LOWER")
patterns = [nlp.make_doc(skill) for skill in ALL_SKILLS]
matcher.add("SKILLS", patterns)


def preprocess_text(text):
    if not text:
        return ""
    text = text.lower()
    text = re.sub(r"[^\w\s\.\+\#]", " ", text)
    text = re.sub(r"\s+", " ", text)
    text = text.strip()
    return text


def _normalize_skill(skill):
    return preprocess_text(skill).replace(" ", "")


def _candidate_skills(text):
    normalized = preprocess_text(text)
    if not normalized:
        return set()

    found = set()
    normalized_key = _normalize_skill(normalized)
    token_set = set(normalized.split())

    direct_keywords = {
        "python": {"python", "py"},
        "numpy": {"numpy", "num py", "np"},
        "pandas": {"pandas", "pan das"},
        "git": {"git", "git hub", "github", "gitlab"},
        "github": {"github", "git hub"},
        "gitlab": {"gitlab", "git lab"},
        "docker": {"docker"},
        "sql": {"sql", "structured query language"},
        "java": {"java"},
        "javascript": {"javascript", "js"},
        "scikit-learn": {"scikit-learn", "scikit learn", "sklearn"},
    }

    for skill, aliases in direct_keywords.items():
        if skill in ALL_SKILLS:
            for alias in aliases:
                alias_key = _normalize_skill(alias)
                if alias_key in normalized_key:
                    found.add(skill)
                    break
                if alias_key in token_set:
                    found.add(skill)
                    break
                if re.search(rf"\b{re.escape(alias_key)}\b", normalized_key):
                    found.add(skill)
                    break

    return found


def extract_skills(text):
    doc = nlp(text)
    matches = matcher(doc)
    found = set()
    for match_id, start, end in matches:
        span = doc[start:end]
        found.add(span.text.lower())

    found.update(_candidate_skills(text))
    return found