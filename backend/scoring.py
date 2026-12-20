"""Document similarity and interpretable skill coverage."""
from collections import Counter
from math import floor, log, sqrt

from .skills import STOP, closest_role, extract, tokenize


def counts(text: str) -> Counter:
    words = [w for w in tokenize(text.lower()) if w not in STOP and not w.isdecimal()]
    terms = Counter(words)
    terms.update(a + " " + b for a, b in zip(words, words[1:]))
    return terms


def cosine(left: Counter, right: Counter) -> float:
    """Smoothed TF-IDF across two documents, using unigrams and bigrams."""
    dot = x = y = 0.0
    for term in dict.fromkeys([*left, *right]):
        a, b = left[term], right[term]
        weight = 1 + log(3 / (1 + bool(a) + bool(b)))
        dot += a * b * weight ** 2
        x += (a * weight) ** 2
        y += (b * weight) ** 2
    return min(1.0, dot / sqrt(x * y)) if x and y else 0.0


def percent(value: float) -> float:
    return floor(value * 1000 + 0.5) / 10


def analyze(resume: str, job: str) -> dict:
    left, right = counts(resume), counts(job)
    skills, required = extract(resume), sorted(extract(job))
    fallback = not required
    if fallback:
        required = [term for term, _ in right.most_common() if " " not in term][:10]
    if not required or not left:
        raise ValueError("Add more detail to both documents, including specific job skills.")
    available = left if fallback else skills
    matched = [s for s in required if s in available]
    coverage = len(matched) / len(required)
    similarity = cosine(left, right)
    role, overlap = closest_role(skills)
    return {
        "score": percent(0.6 * coverage + 0.4 * similarity),
        "coverage": percent(coverage),
        "similarity": percent(similarity),
        "matched": matched,
        "missing": [s for s in required if s not in available],
        "fallback": fallback,
        "role": role,
        "overlap": percent(overlap),
    }
