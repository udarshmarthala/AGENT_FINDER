# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

# JobMatch — Resume-Based Job Fetcher & Ranker

## What this project does
Parses a user's resume, extracts skills/experience/role-level, fetches currently
live job postings from public job-board APIs, and ranks them by match quality
against the resume so the highest-probability-of-selection jobs surface first.

## Current state
- `index.html` — static marketing landing page (no build step)
- `src/` — Python core (resume parser, matcher, ranker, 4 job sources)
- `backend/` — FastAPI web server wrapping `src/`
- `frontend/` — Vite + React SPA (TypeScript)

## Commands

### Web app (primary)
```bash
# Install Python deps
pip install -r requirements.txt

# Install frontend deps
cd frontend && npm install

# Run both together (backend :8000, frontend :5173)
./dev.sh

# Or separately:
uvicorn backend.main:app --reload --port 8000
cd frontend && npm run dev

# Production build (React → backend/static)
cd frontend && npm run build
```

### CLI (alternative)
```bash
python -m src.main --resume resumes/sample.pdf --role "backend engineer" --location remote
```

### Tests + lint
```bash
pytest tests/
ruff check src/ backend/
```

## Web app architecture
- `backend/main.py` — FastAPI app, mounts `/api` router, serves `frontend/dist/` at `/` in prod
- `backend/routers/jobs.py` — `POST /api/match` (multipart PDF upload → JSON ranked results), `GET /api/health`
- `frontend/src/api.ts` — typed fetch wrapper, all API types exported here
- `frontend/src/App.tsx` — state machine: idle → loading → results | error
- `frontend/src/components/` — `ResumeUpload` (drag-drop), `JobCard`, `ScoreBar`, `ResultsView`
- Vite dev proxy: `/api/*` → `http://localhost:8000`

## AI features (`src/ai_assistant.py`)

Two Claude-powered features, both requiring `ANTHROPIC_API_KEY` in `.env`:

| Feature | Endpoint | How it works |
|---------|----------|--------------|
| **Fit explanation** | `POST /api/explain` | Sends resume + job to `claude-opus-4-7` with adaptive thinking. Resume text is prompt-cached — repeated calls for the same resume (different jobs) hit the cache after the first request. |
| **Cover letter** | `POST /api/cover-letter` | Streams a 3-paragraph cover letter as Server-Sent Events. Same prompt-caching on resume. Frontend reads SSE chunks and renders text progressively in `CoverLetterModal`. |

Both features live in `src/ai_assistant.py` — `explain_fit()` (sync, returns str) and `stream_cover_letter()` (generator, yields str chunks).

Frontend: `useExplainFit` and `useCoverLetter` hooks in `frontend/src/useAI.ts` manage state and fetch. `FitExplanation` and `CoverLetterModal` components render results inside `JobCard`.

## /api/match response shape
```json
{
  "resume": { "skills": [], "seniority": "mid", "years_experience": 5, "role_hints": [] },
  "results": [{
    "title": "", "company": "", "location": "", "url": "", "source": "", "posted_date": "",
    "scores": { "skill_overlap": 0.0, "role_similarity": 0.0, "seniority_fit": 0.0, "total": 0.0 }
  }]
}
```

## Original commands

### Landing page
- Open in browser: `open index.html`
- Chrome headless screenshot (full page): `node screenshot.js`
- Chrome headless screenshots (per section): `node screenshot_sections.js`
- Install screenshot deps: `npm install`

### Planned Python backend
- Install deps: `pip install -r requirements.txt`
- Run: `python src/main.py --resume resumes/sample.pdf --role "backend engineer" --location remote`
- Run tests: `pytest tests/`
- Lint: `ruff check src/`

## Landing page architecture (`index.html`)

Single self-contained file — all CSS, SVG, and HTML inline. No build step. Loads Tailwind CSS from CDN, Inter/Manrope/JetBrains Mono from Google Fonts.

**Section order:**
1. Nav — fixed, blur backdrop
2. Hero — full-viewport with floating SVG info cards (Resume, Live Jobs, Match Score, Top matches) around a central "MATCHING ENGINE" orb. SVG positioned `right: 0; width: 64%` inside `overflow: hidden` hero.
3. Pipeline intro — isometric 4-layer stack diagram (Job Sources → Web/APIs → JobMatch Pipeline → Ranked Results)
4. Stage 1 Parse — resume_parser.py flow: PDF → spaCy NER → skill vector
5. Stage 2 Fetch — job_sources/ aggregation hub: Adzuna, Remotive, RemoteOK, USAJobs → common schema
6. Stage 3 Rank — matcher.py/rank.py: SKILLS + TF-IDF + SENIORITY + COSINE → scorer
7. Foundation strip — pipeline wordmark + animated pulse line
8. Mission — dark panel with ranked results bar chart
9. Final CTA — open beta call to action
10. Footer — product/sources/developers/legal nav columns

**SVG approach:** All illustrations are inline SVG with `<defs>` filters (feDropShadow elevation, blueGlow, stackShadow), radial/linear gradients, and `<clipPath>` for avatar circles. Hero cards use `filter="url(#cardShadow)"` with two-layer feDropShadow for depth.

**Design tokens (Tailwind extend):**
- `primary: #2f54eb`, `primary-dark: #1f3fbb`, `primary-soft: #e7eeff`
- `text-main: #1c1c1e`, `text-secondary: #6b7280`
- Fonts: `display` = Manrope (headings), `mono` = JetBrains Mono (labels/code), `sans` = Inter (body)

## Planned Python backend structure
```
src/
├── resume_parser.py       # pdfplumber + spaCy NER → skills, seniority, role
├── job_sources/
│   ├── adzuna.py          # needs ADZUNA_APP_ID + ADZUNA_API_KEY in .env
│   ├── remotive.py        # no key needed
│   └── remoteok.py        # no key needed
├── matcher.py             # TF-IDF cosine similarity — all scoring lives here only
├── rank.py                # combine + sort across sources
└── main.py                # CLI entrypoint
```

## Job sources (ToS-safe APIs only)
- Adzuna API — needs free key from https://developer.adzuna.com
- Remotive API — no key needed
- RemoteOK API — no key needed
- USAJobs API — needs free key
Do NOT scrape LinkedIn, Indeed, or Glassdoor.

## Adding a new job source
Drop a `.py` file in `src/job_sources/` that exposes:
```python
def fetch_jobs(query: str, location: str) -> list[dict]: ...
```
The aggregator auto-discovers it via `pkgutil.iter_modules` — no registration, no import, no list to update. If the module returns `[]` (e.g. missing API key), it is silently skipped.

## Conventions (for when backend is built)
- Every job-source module exposes exactly: `fetch_jobs(query: str, location: str) -> list[dict]`
- Common schema: `{title, company, location, description, url, posted_date, source}` — no source-specific fields upstream
- All scoring lives in `matcher.py` only — never inline elsewhere
- `requests` calls must use `timeout=10`
- API keys via `.env` / `python-dotenv` — keep `.env.example` in sync
- Match output shows three separate sub-scores (skill overlap, role similarity, seniority alignment) — never collapse into one opaque number
- Log sources that return 0 results vs errored — silent failures hide match quality issues
