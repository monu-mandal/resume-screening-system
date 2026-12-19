# Resume Screening System

**Version 2.0 · FolioMatch** upgrades the original Python and Streamlit resume screener in this repository. [See what changed](CHANGELOG.md) or explore the [original project notes](docs/original-README.md).

**[Try the interactive demo](./FolioMatch-Demo.html)** · [Run locally](#run-locally) · [Deploy](#deploy) · [Scoring](#how-the-score-works)

On GitHub, open the demo link, click **Download raw file**, then open the saved HTML in a modern browser. The sample report opens immediately. No account, installation or API key is needed. The single-file demo accepts pasted text. The hosted app also reads PDF, DOCX and TXT files.

## Can it tell different jobs apart?

Start with Maya's fictional analyst resume. Switch the role from **Data Analyst** to **Backend Engineer** to **Registered Nurse**. Select a skill to read the words that triggered it. Then switch back to Data Analyst, add “Built a Power BI dashboard” to the sample resume and select **Analyze resume**. Skill coverage should rise from 85.7% to 100%.

| Sample resume ↓ / Job → | Data Analyst | Backend Engineer | Registered Nurse |
| --- | ---: | ---: | ---: |
| Data Analyst | **66.3%** | 21.5% | 0% |
| Backend Engineer | 9.1% | **53.7%** | 0% |
| Registered Nurse | 0% | 0% | **59.0%** |

Run `npm run evaluate` to reproduce all nine comparisons. Each sample scores highest against its intended role. These three hand-written profiles illustrate behavior. They cannot establish real-world accuracy or fairness. The nursing example also shows why the default 60% target would be a poor automatic cutoff.

## Features

- Compare an editable resume and job description side by side, with light and dark themes and a mobile layout.
- Read PDF, DOCX tables and UTF-8 TXT files up to 5 MB. English OCR runs on PDF pages without embedded text, up to 12 pages per PDF.
- Inspect matched and absent terms, check source sentences, adjust the target and print a report or save it as PDF.
- Compare ten recent reports in memory. The latest report replaces stale results whenever text changes and you run the analysis again.
- Process documents in the browser. There is no resume API, database, analytics tracker or third-party model call. The static host serves the app, fonts, PDF worker and OCR assets. It can log normal asset requests. History includes filenames and detected terms. Reload to clear session history. Printed files remain on your device.

## How the score works

1. Normalize Unicode and tokenize technical terms, preserving punctuation in C++, C# and Node.js. Match whole phrases with a prefix tree. Aliases such as JS and JavaScript count once. JavaScript alone cannot satisfy Java.
2. Divide the number of matching job skills by the number of unique detected job skills. When there are none, use up to ten frequent non-stopword job terms and label the result as keyword coverage.
3. Calculate cosine similarity over word and word-pair counts with smoothed inverse document frequency fitted to the two texts.
4. Combine **60% coverage + 40% similarity**. Round the final result to one decimal place. The target only changes the comparison label. For the analyst demo, 6 out of 7 skills match, and text similarity is about 37.1%.
5. Show an optional related occupation only for at least four shared terms and a binary cosine similarity of at least 0.5. This heuristic has no effect on the score.

The index covers 923 occupational profiles and 8,786 distinct raw terms from the supplied O*NET extracts. The matcher filters ambiguous terms and adds selected aliases. Run `python3 scripts/build.py` from the project root to regenerate the JSON after changing the source tables. Python is optional for development and unused at runtime.

### Limitations

Use this for resume review and exploration. A mention does not establish proficiency, and a missing term can reflect wording. Negation, required versus preferred skills, repetition, uncommon synonyms, complex layouts and scanned text may distort the score. Review extracted text and evaluate people individually. Do not automate hiring decisions with this score. OCR can be slow on phones. DOCX headers, images and embedded objects are outside the text reader. Use pasted text if a file is encrypted, unreadable or too long.

## Run locally

Use Node.js 24 and npm.

```sh
npm ci
npm run dev
```

Open the URL printed in the terminal. Append `#demo` to start with the live example.

| Command | Purpose |
| --- | --- |
| `npm test` | Check the matcher and scoring regressions |
| `npm run evaluate` | Compare the three sample profiles across all three jobs |
| `npm run build` | Create the static site in `dist/` |
| `npm run preview` | Serve the production build locally |
| `npm run demo` | Regenerate the portable HTML after changing the app |
| `npx playwright install chromium` then `npm run e2e` | Test the built site and portable demo after both builds |

The CI workflow runs the scoring checks, builds and browser tests. Commit the regenerated HTML when you update the demo. The production build copies local PDF and OCR resources into a generated folder. Avoid opening the built index directly from disk. Use the standalone demo for that.

## Deploy

Commit the extracted project contents at the repository root, including `.github/`. Keep `node_modules/`, `public/runtime/` and `dist/` out of Git. The site needs no secrets.

- **GitHub Pages** — Under **Settings → Pages**, choose **GitHub Actions**. Open **Actions → Publish demo → Run workflow** on the default branch. The workflow summary provides a direct demo link. Rerun it to publish updates.
- **Vercel** — Import the repository as a Vite project. The included configuration builds with `npm run build` and serves `dist`.
- **Render** — Import the blueprint in `render.yaml` or create a Static Site with build command `npm ci && npm run build` and publish directory `dist`.

After publishing, put your deployed URL ending in `/#demo` in the GitHub **About → Website** field and add it above the portable demo link. Verify one upload and one scanned PDF on your deployed origin. Test a mobile browser before sharing widely.

## Project notes

This version ports the original Python/Streamlit document comparison workflow to browser JavaScript. It uses Vite, PDF.js, Tesseract.js, fflate and Lucide. The matching code is in [src/engine.js](src/engine.js), file handling in [src/parse.js](src/parse.js) and example content in [src/examples.js](src/examples.js). The portable demo and full site share the same scoring code.

Contains adapted [O*NET® Database](https://www.onetcenter.org/database.html) material from the U.S. Department of Labor, Employment and Training Administration (USDOL/ETA), used under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). The supplied extracts were grouped, filtered and normalized. O*NET® is a trademark of USDOL/ETA. USDOL/ETA has not approved or endorsed these modifications. See [third-party notices](public/NOTICES.txt).
