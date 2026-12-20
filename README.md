# Resume Screening System

**Version 2.1 · FolioMatch** pairs a Vite frontend with a Python FastAPI backend. Choose on-device scoring or submit extracted text to the API. [See what changed](CHANGELOG.md) or explore the [original project notes](docs/original-README.md).

**[Try the interactive demo](./FolioMatch-Demo.html)** · [Run locally](#run-locally) · [Deploy](#deploy) · [Scoring](#how-the-score-works)

On GitHub, open the demo link, click **Download raw file**, then open the saved HTML in a modern browser. The sample report opens immediately. No account, installation or API key is needed. Click **Upload** beside **Resume** or **Job description** to replace that sample with a PDF, Word (.doc or .docx) or TXT file. Review the extracted text in both fields, then click **Analyze resume**. You can also paste text. The portable demo reads selectable PDF text offline. Use the full app for scanned PDFs. To try server scoring, run the full app below, open the demo, select **Python API**, then click **Analyze resume**.

## Can it tell different jobs apart?

Start with Maya's fictional analyst resume. Switch the role from **Data Analyst** to **Backend Engineer** to **Registered Nurse**. Select a skill to read the words that triggered it. Then switch back to Data Analyst, add “Built a Power BI dashboard” to the sample resume and select **Analyze resume**. Skill coverage should rise from 85.7% to 100%.

| Sample resume ↓ / Job → | Data Analyst | Backend Engineer | Registered Nurse |
| --- | ---: | ---: | ---: |
| Data Analyst | **66.3%** | 21.5% | 0% |
| Backend Engineer | 9.1% | **53.7%** | 0% |
| Registered Nurse | 0% | 0% | **59.0%** |

Run `npm --prefix frontend run evaluate` to reproduce all nine comparisons. Each sample scores highest against its intended role. These three hand-written profiles illustrate behavior. They cannot establish real-world accuracy or fairness. The nursing example also shows why the default 60% target would be a poor automatic cutoff.

## Features

- Compare an editable resume and job description side by side, with light and dark themes and a mobile layout.
- Both fields accept PDF (up to 12 pages), Word 97–2003 binary DOC, DOCX including tables, and UTF-8 TXT. Each file can be up to 5 MB. The text limits are 60,000 characters for a resume and 20,000 for a job description. In the full and static web apps, English OCR runs on PDF pages without embedded text.
- Inspect matched and absent terms, check source sentences, adjust the target and print a report or save it as PDF.
- Compare ten recent reports in memory. The latest report replaces stale results whenever text changes and you run the analysis again.
- **On device** is selected by default. The browser runs the matcher locally. The standalone demo and static builds support this mode only.
- **Python API** sends resume and job description text to the same origin over HTTP POST for scoring. The browser keeps the original file and filename. The API does not save documents or log request bodies. Use HTTPS for hosted deployments and check proxy logging policies before processing personal information.
- History stores report details and filenames in browser memory. Reloading clears the session. Exported PDFs remain on the device.

## Project structure

| Directory | Responsibility |
| --- | --- |
| [frontend/](frontend/) | Vite UI, file parsing, English OCR, report rendering, offline scoring and [API client](frontend/src/api.js) |
| [backend/](backend/) | FastAPI [routes and validation](backend/main.py), [phrase matching](backend/skills.py), [scoring](backend/scoring.py) and API tests |
| [data/](data/) | Shared occupation index, skill aliases, exclusions, stop words and source tables |
| [scripts/](scripts/) | Rebuild the occupation index from the original O*NET tables |

Both scoring engines use the same rules. The backend computes its own report directly from text. Browser scoring keeps the demo usable without a network or Python installation. Tests compare the complete reports on representative inputs.

## How the score works

1. Normalize Unicode and tokenize technical terms, preserving punctuation in C++, C# and Node.js. Match whole phrases with a prefix tree. Aliases such as JS and JavaScript count once. JavaScript alone cannot satisfy Java.
2. Divide the number of matching job skills by the number of unique detected job skills. When there are none, use up to ten frequent non-stopword job terms and label the result as keyword coverage.
3. Calculate cosine similarity over word and word-pair counts with smoothed inverse document frequency fitted to the two texts.
4. Combine **60% coverage + 40% similarity**. Round the final result to one decimal place. The target only changes the comparison label. For the analyst demo, 6 out of 7 skills match, and text similarity is about 37.1%.
5. Show an optional related occupation only for at least four shared terms and a binary cosine similarity of at least 0.5. This heuristic has no effect on the score.

The index covers 923 occupational profiles and 8,786 distinct raw terms from the supplied O*NET extracts. The matcher filters ambiguous terms and adds selected aliases. Run `python3 scripts/build.py` from the project root to regenerate the JSON after changing the source tables. The backend loads the shared JSON at startup. Restart it and rebuild the frontend after updating the data.

### Limitations

Use this for resume review and exploration. A mention does not establish proficiency, and a missing term can reflect wording. Negation, required versus preferred skills, repetition, uncommon synonyms, complex layouts and scanned text may distort the score. Review extracted text and evaluate people individually. Do not automate hiring decisions with this score. OCR can be slow on phones. The Word reader focuses on body text. Headers, images, embedded objects and complex fields may be missing. Save older Word versions or RTF files as DOCX first. Use pasted text if a file is encrypted, unreadable or too long.

## Run locally

Run these commands from the repository root using Python 3.12 and Node.js 24. Activate a Python virtual environment first.

**Terminal 1 — API**

```sh
python -m pip install -r backend/requirements-test.txt
python -m uvicorn backend.main:app --reload --port 8000
```

**Terminal 2 — frontend**

```sh
npm ci --prefix frontend
npm --prefix frontend run dev
```

Open the URL printed by Vite. The dev server proxies `/api` to port 8000. Append `/#demo` to the origin to open the interactive sample. The analysis mode selector sits below the two inputs. If the server is unavailable, choose **On device**.

### API

Explore [Swagger UI](http://127.0.0.1:8000/docs) locally. `GET /api/health` returns service status. `POST /api/analyze` accepts JSON with a resume of up to 60,000 characters and a job description of up to 20,000. Requests require Content-Length and are capped at 512,000 bytes.

```sh
curl http://127.0.0.1:8000/api/analyze -H 'Content-Type: application/json' -d '{"resume":"Python and SQL","job":"Python, SQL and Docker"}'
```

The report includes the overall score, skill coverage, similarity, matched and missing terms, fallback flag and optional occupation match. The target percentage only affects the UI.

### Checks

```sh
python -m unittest backend.test_api
npm --prefix frontend test
npm --prefix frontend run evaluate
npm --prefix frontend run build
npm --prefix frontend run demo
cd frontend
npx playwright install chromium
npm run e2e
```

The browser tests start FastAPI on port 4173 and serve the compiled frontend. Regenerate and commit the portable HTML whenever its source changes.

## Deploy

**Full stack on Render** — Import the root blueprint in [render.yaml](render.yaml). The multi-stage [Dockerfile](Dockerfile) builds Vite and serves the result alongside the API on a single origin. Choose a Docker web service for this version. If an older static service already exists, it only supports local analysis. No database or API keys are required.

```sh
docker build -t foliomatch .
docker run --rm -p 8000:8000 foliomatch
```

**Static demo on Vercel** — Import the repository at its root. The supplied configuration installs frontend dependencies and runs the static build. For a manual build use `npm --prefix frontend run build:static` and publish `frontend/dist`.

**Static demo on GitHub Pages** — Under Settings → Pages choose GitHub Actions, then run Actions → Publish demo on the default branch. Add the resulting URL ending in `/#demo` to the repository website field.

For public API deployments configure request limits and monitoring at the host. The example API is unauthenticated. Validate the deployment on your own infrastructure before handling real resumes.

## Credits

Contains adapted [O*NET® Database](https://www.onetcenter.org/database.html) material from the U.S. Department of Labor, Employment and Training Administration (USDOL/ETA), used under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). The supplied extracts were grouped, filtered and normalized. O*NET® is a trademark of USDOL/ETA. USDOL/ETA has not approved or endorsed these modifications. See [third-party notices](frontend/public/NOTICES.txt).
