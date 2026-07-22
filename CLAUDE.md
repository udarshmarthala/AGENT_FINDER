# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

# JobMatch — Resume-Based Job Fetcher & Ranker

## What this project does
Parses a user's resume, extracts skills/experience/role-level, fetches currently
live job postings from public job-board APIs, and ranks them by match quality
against the resume so the highest-probability-of-selection jobs surface first.

## Current state
- `index.html` — complete static marketing landing page (no build step)
- `src/` — Python backend, ~half implemented:
  - ✅ `resume_parser.py` — pdfplumber + spaCy NER, keyword fallback
  - ✅ `job_sources/remotive.py` + `remoteok.py` — two keyless sources
  - ✅ `job_sources/__init__.py` — concurrent multi-source fetch
  - ✅ `matcher.py` — TF-IDF cosine + skill overlap + seniority fit
  - ✅ `rank.py` — sort + dedup by URL
  - ✅ `main.py` — CLI with rich table output
  - ✅ `job_sources/adzuna.py` — skips gracefully if `ADZUNA_APP_ID`/`ADZUNA_API_KEY` unset
  - ✅ `job_sources/usajobs.py` — skips gracefully if `USAJOBS_API_KEY`/`USAJOBS_USER_AGENT` unset

## Commands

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
