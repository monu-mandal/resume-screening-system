import re
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity
from utils.brain_loader import OCCUPATIONS


def _term_in_text(term, text):
    pattern = r"\b" + re.escape(term) + r"\b"
    return re.search(pattern, text) is not None


def _tfidf_similarity(text_a, text_b):
    if not text_a.strip() or not text_b.strip():
        return 0.0
    try:
        vectorizer = TfidfVectorizer(ngram_range=(1, 2), stop_words="english", max_features=5000)
        tfidf_matrix = vectorizer.fit_transform([text_a, text_b])
        score = cosine_similarity(tfidf_matrix[0], tfidf_matrix[1])[0][0]
        return float(score)
    except Exception:
        return 0.0


def _skill_overlap(resume_skills, jd_skills):
    if not jd_skills:
        return 0.0
    matched = resume_skills & jd_skills
    return len(matched) / len(jd_skills)


def get_top_keywords(resume_text, jd_text, top_n=10):
    if not resume_text.strip() or not jd_text.strip():
        return []
    try:
        vectorizer = TfidfVectorizer(ngram_range=(1, 2), stop_words="english", max_features=5000)
        tfidf_matrix = vectorizer.fit_transform([resume_text, jd_text])
        feature_names = vectorizer.get_feature_names_out()
        jd_weights = tfidf_matrix[1].toarray()[0]
        scored_terms = sorted(zip(feature_names, jd_weights), key=lambda x: x[1], reverse=True)
        return [term for term, weight in scored_terms if weight > 0][:top_n]
    except Exception:
        return []


def _keyword_fallback_score(resume_text, jd_text, top_n=10):
    top_terms = get_top_keywords(resume_text, jd_text, top_n)
    if not top_terms:
        return 0.0
    matched = sum(1 for term in top_terms if _term_in_text(term, resume_text))
    return matched / len(top_terms)


def calculate_match_score(resume_text, jd_text, resume_skills, jd_skills, text_weight=0.4, skill_weight=0.6):
    tfidf_score = _tfidf_similarity(resume_text, jd_text)
    if jd_skills:
        skill_score = _skill_overlap(resume_skills, jd_skills)
    else:
        skill_score = _keyword_fallback_score(resume_text, jd_text)
    blended = (tfidf_score * text_weight + skill_score * skill_weight) * 100
    return round(min(blended, 100), 1)


def get_matched_skills(resume_skills, jd_skills):
    return resume_skills & jd_skills


def get_missing_skills(resume_skills, jd_skills):
    return jd_skills - resume_skills


def predict_role(resume_skills):
    if not resume_skills:
        return None, 0.0
    best_title, best_score = None, 0.0
    for title, skills_list in OCCUPATIONS.items():
        occupation_skills = set(skills_list)
        if not occupation_skills:
            continue
        union = resume_skills | occupation_skills
        score = len(resume_skills & occupation_skills) / len(union) if union else 0.0
        if score > best_score:
            best_title, best_score = title, score
    return best_title, round(best_score * 100, 1)