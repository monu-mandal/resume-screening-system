from utils.matcher import (
    get_matched_skills,
    get_missing_skills,
    calculate_match_score,
    _term_in_text,
)


def test_get_matched_skills():
    resume_skills = {"python", "java", "sql"}
    jd_skills = {"python", "sql", "excel"}
    result = get_matched_skills(resume_skills, jd_skills)
    assert result == {"python", "sql"}


def test_get_missing_skills():
    resume_skills = {"python", "java"}
    jd_skills = {"python", "excel", "aws"}
    result = get_missing_skills(resume_skills, jd_skills)
    assert result == {"excel", "aws"}


def test_calculate_match_score_perfect_overlap():
    resume_text = "python java machine learning"
    jd_text = "python java machine learning"
    resume_skills = {"python", "java"}
    jd_skills = {"python", "java"}
    score = calculate_match_score(resume_text, jd_text, resume_skills, jd_skills)
    assert score > 90


def test_calculate_match_score_no_overlap():
    resume_text = "cooking baking recipes"
    jd_text = "surgery diagnosis medicine"
    resume_skills = {"cooking"}
    jd_skills = {"surgery"}
    score = calculate_match_score(resume_text, jd_text, resume_skills, jd_skills)
    assert score < 20


def test_term_in_text_word_boundary():
    assert _term_in_text("ai", "i love ai and machine learning") is True
    assert _term_in_text("ai", "detail maintain explain") is False