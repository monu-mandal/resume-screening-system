# Resume Screener

An NLP-powered resume screening tool that matches resumes against job descriptions using TF-IDF similarity and skill-overlap scoring — built on a 250-occupation skill taxonomy sourced from the U.S. Department of Labor's O*NET database.

## Features

- Upload resumes in PDF or DOCX format
- OCR fallback (Tesseract) for image-based/scanned PDF content that standard text extraction can't read
- Skill extraction via spaCy's `PhraseMatcher` against a 5,000+ term vocabulary spanning 250 occupations
- Match scoring blending TF-IDF + cosine similarity (40%) with skill overlap (60%)
- Keyword-based fallback scoring for job descriptions that don't name specific recognized skills
- Automatic role prediction — infers the most likely job title from a resume's extracted skills
- Interactive Streamlit dashboard with match gauge, matched/missing skill tags, and comparison chart
- Adjustable match threshold via sidebar slider

## Tech stack

**NLP & ML:** spaCy (`PhraseMatcher`), scikit-learn (`TfidfVectorizer`, `cosine_similarity`)
**Document processing:** pdfplumber, pytesseract + pdf2image (OCR), python-docx
**Data:** pandas, O*NET database (occupation & skill taxonomy)
**Visualization / UI:** Streamlit, Plotly
**Testing:** pytest
**Config:** python-dotenv

## How it works

1. **Resume upload** (PDF/DOCX) → text extraction via `pdfplumber` / `python-docx`. Pages with no extractable text (e.g. image-based headers from design templates) fall back to Tesseract OCR.
2. **Text cleaning** via regex — lowercase, strip noise symbols, collapse whitespace.
3. **Skill extraction** — spaCy's `PhraseMatcher` checks cleaned text against a 5,418-term vocabulary built from O*NET's Software Skills and Knowledge datasets across 250 real occupations.
4. **Scoring** — TF-IDF cosine similarity between resume and job description text, blended with a skill-overlap ratio (or a keyword-fallback score if the job description names no recognized taxonomy skills).
5. **Role prediction** — Jaccard similarity between the resume's extracted skill set and each of 250 occupation skill profiles; the highest-scoring occupation is returned as the predicted role.
6. **Results** rendered via Streamlit: match score gauge, predicted role, matched/missing skill tags, and a comparison bar chart.

## Setup

```bash
git clone <your-repo-url>
cd resume-screening-system
python -m venv venv
venv\Scripts\activate        # Windows
pip install -r requirements.txt
python -m spacy download en_core_web_sm
```

Install Tesseract OCR and Poppler (links below), then create a `.env` file in the project root:

```
TESSERACT_CMD=C:\Program Files\Tesseract-OCR\tesseract.exe
POPPLER_PATH=C:\path\to\poppler\Library\bin
```

Run the app:

```bash
streamlit run app.py
```

Run tests:

```bash
python -m pytest
```

**OCR dependencies:**
- Tesseract: https://github.com/UB-Mannheim/tesseract/wiki
- Poppler: https://github.com/oschwartz10612/poppler-windows/releases

**Regenerating the skill brain (optional):** `data/skills_brain.json` is already included in this repo and is required at runtime — the app doesn't rebuild it automatically. To regenerate it from source, download `Occupation Data.txt`, `Software Skills.txt`, and `Knowledge.txt` from [onetcenter.org/database.html](https://www.onetcenter.org/database.html) into `data/`, then run:

```bash
python -m utils.build_skills_brain
```

## Screenshots

![Application Screenshot 2](screenshots/screenshot_02.png)

![Application Screenshot 1](screenshots/screenshot_01.png)

## Known limitations

- Skill/role matching uses **exact-phrase matching** against a fixed taxonomy — it won't recognize synonyms or rephrased skills (e.g. "patient care" vs. the taxonomy's "medicine and dentistry").
- TF-IDF similarity only rewards literal shared vocabulary; two texts describing the same role in very different words can score lower than a human reviewer would expect.
- OCR text extraction (for image-based PDF content) is not 100% accurate and can misread characters.
- Role prediction is currently capped at 250 occupations, out of O*NET's full 900+.

## Future improvements

- Semantic/embedding-based matching (e.g. Sentence-BERT) to catch paraphrased or synonymous skills that exact-phrase matching misses
- Expand occupation coverage beyond 250
- Fuzzy matching for near-miss skill terms
- Per-domain weighting (e.g. weight "Knowledge" areas higher for non-technical roles)

## What I learned

Don't rush to outside help the moment you hit a bug. I ran into several import errors and turned to GitHub Copilot for a quick fix — but it ended up erasing a feature I'd built and replacing it with its own logic I didn't understand, so I had to backtrack and fix it properly myself. Around the same time, I also realized my import errors were caused by running files with VS Code's Run button instead of the terminal — switching to the terminal resolved that class of bug entirely. Beyond that, I learned how many real limitations pdfplumber has (it can't read text that's actually rendered as an image), and how genuinely useful the regex module is for cleaning and working with text-based data.
Then, while testing the app, I ran into another issue: pasting a doctor job description against an AI Engineer resume still showed a 30% match, which was clearly wrong. I traced it to a fallback value in my own scoring logic that was silently guaranteeing a minimum score regardless of actual relevance — so I cleaned that up too.