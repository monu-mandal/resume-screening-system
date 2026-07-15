from utils.nlp_processor import preprocess_text, extract_skills


def test_preprocess_text_lowercases():
    result = preprocess_text("PYTHON Java")
    assert result == "python java"


def test_preprocess_text_removes_symbols():
    result = preprocess_text("Skills: Python© & Java¢")
    assert "©" not in result
    assert "¢" not in result


def test_preprocess_text_collapses_whitespace():
    result = preprocess_text("python    java")
    assert result == "python java"


def test_extract_skills_finds_known_terms():
    text = "I have experience with python and microsoft excel"
    result = extract_skills(text)
    assert "python" in result
    assert "microsoft excel" in result


def test_extract_skills_ignores_unknown_words():
    text = "banana apple sunshine"
    result = extract_skills(text)
    assert len(result) == 0