import re
import spacy
from spacy.matcher import PhraseMatcher
from utils.brain_loader import ALL_SKILLS

nlp = spacy.load("en_core_web_sm")
matcher = PhraseMatcher(nlp.vocab, attr="LOWER")
patterns = [nlp.make_doc(skill) for skill in ALL_SKILLS]
matcher.add("SKILLS", patterns)


def preprocess_text(text):
    text = text.lower()
    text = re.sub(r"[^\w\s\.\+\#]", " ", text)
    text = re.sub(r"\s+", " ", text)
    return text.strip()


def _candidate_skills(text):
    normalized = preprocess_text(text)
    found = set()
    tokens = set(normalized.split())
    for skill in ALL_SKILLS:
        skill_norm = preprocess_text(skill)
        if skill_norm in tokens:
            found.add(skill)
            continue
        if re.search(rf"\b{re.escape(skill_norm)}\b", normalized):
            found.add(skill)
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