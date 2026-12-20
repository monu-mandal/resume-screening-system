# Resume Screening System · Project history

## 2.1.0 · Frontend and backend split

- Moved Vite, parsing, browser tests and the portable demo builder to `frontend/`.
- Added `backend/` with FastAPI, independent Python scoring, validation, health checks and API tests.
- Both engines read common rules in `data/`. Browser scoring remains the default for privacy.
- Render uses a Docker web service for both layers. Vercel and Pages use the static build.
- Run npm commands from `frontend/` or use `npm --prefix frontend` from the root.

## 2.0.0 · FolioMatch

The goal remains the same. Compare a resume with a job description and explain the score. Moving analysis into the visitor’s browser keeps documents on their device and makes the demo usable on static hosting.

| Area | Original implementation | Version 2.0 |
| --- | --- | --- |
| Matching | spaCy phrases and substring aliases | Whole-token phrases with explicit aliases |
| Scoring | 60% coverage and 40% TF-IDF similarity | Same weighting with visible components and clickable evidence |
| Occupation index | First 250 occupations | 923 profiles from the same raw tables |
| Files | Python PDF and DOCX parsers, system OCR | Browser PDF, DOCX and TXT readers with local English OCR |
| Review | One result with a threshold | Editable demo, session history and printable reports |
| Testing | Python unit tests | Node tests, browser tests and nine reproducible sample comparisons |

### Why change the matcher?

An alias search could find “py” inside “copy” and “java” inside “JavaScript”. The new matcher checks whole tokens. The [regression tests](frontend/tests/scoring.test.js) cover both cases. Text overlap still misses context such as “no experience with Python”. Review the supporting sentence before interpreting a match.

### Migration

Use Node.js 24 and follow the [current setup](README.md#run-locally). Retire the Streamlit start command when switching hosts. The raw occupation, knowledge and software tables remain in place. The JSON index has a new schema and must be used with the matching version of the app.

## Original Streamlit implementation

The uploaded GitHub snapshot identifies commit `be5987d027e9cb1510f328cce59c7e150dd456eb`. Use that revision to reproduce the old Python app. The [original README](docs/original-README.md) and [original interface screenshots](docs/screenshots/) are retained as project history.
