# JobMatch — Resume-Based Job Fetcher & Ranker

## What this project does
Parses a user's resume, extracts skills/experience/role-level, fetches currently
live job postings from public job-board APIs, and ranks them by match quality
against the resume so the highest-probability-of-selection jobs surface first.

## Tech stack
- Python 3.11+
- `pdfplumber` or `pypdf` — resume text extraction (PDF input)
- `spacy` (en_core_web_sm) — skill/entity extraction from resume text
- `requests` — API calls to job boards
- `scikit-learn` (TF-IDF + cosine similarity) — resume-to-job-description match scoring
- `python-dotenv` — API keys / secrets
- `rich` or plain CLI output — results display (v1 is CLI, not a web app)

## Job sources (use free/no-scraping APIs only — ToS-safe)
- Adzuna API (https://developer.adzuna.com) — needs free API key
- Remotive API (https://remotive.com/api/remote-jobs) — no key needed
- RemoteOK API (https://remoteok.com/api) — no key needed
- USAJobs API (if targeting US gov roles) — needs free key
Do NOT scrape LinkedIn, Indeed, or Glassdoor directly — against ToS and fragile.
If a source requires an API key, read it from `.env`, never hardcode it.

## Project structure
```
jobmatch/
├── CLAUDE.md
├── .env                      # API keys (gitignored)
├── .env.example               # documents required keys, committed
├── requirements.txt
├── resumes/                   # sample input resumes (gitignored except sample)
├── src/
│   ├── resume_parser.py       # extract text + structured skills from resume
│   ├── job_sources/
│   │   ├── adzuna.py
│   │   ├── remotive.py
│   │   └── remoteok.py
│   ├── matcher.py             # scoring: resume vector vs job description vector
│   ├── rank.py                # combine + sort results across sources
│   └── main.py                # CLI entrypoint
└── tests/
    └── test_matcher.py
```

## Commands
- Install deps: `pip install -r requirements.txt`
- Run: `python src/main.py --resume resumes/sample.pdf --role "backend engineer" --location remote`
- Run tests: `pytest tests/`
- Lint: `ruff check src/`

## Conventions
- Every job-source module exposes one function: `fetch_jobs(query: str, location: str) -> list[dict]`,
  returning a common schema: `{title, company, location, description, url, posted_date, source}`.
  New sources must conform to this schema — don't leak source-specific fields upstream.
- Match scoring lives ONLY in `matcher.py`. Don't compute similarity scores inline elsewhere.
- Never call a job-source API without a timeout (`requests` calls: `timeout=10`).
- All API keys go through `.env` via `python-dotenv` — never commit real keys. Keep `.env.example` in sync
  whenever a new key is introduced.
- Log which sources returned 0 results vs errored — silent failures make debugging matches impossible.
- Resume parsing should degrade gracefully: if `spacy` NER misses a skill, fall back to simple keyword
  matching against a curated skills list rather than failing the whole run.

## Match scoring notes
"High chance of selection" is approximated (not guaranteed) via:
1. Skill overlap (resume skills intersect job description keywords) — weighted highest
2. Title/role similarity (TF-IDF cosine between resume summary and job title+description)
3. Seniority alignment (avoid ranking senior roles highly for entry-level resumes, and vice versa)
Keep these three factors as separate, inspectable sub-scores in the output — don't collapse into
one opaque number. The user should be able to see why a job ranked high.

## What NOT to do
- Don't scrape sites without a public API — this breaks ToS and the results are unreliable anyway.
- Don't hardcode a single job source; the whole point is aggregating across several.
- Don't over-promise in output text — phrase results as "match score" or "estimated fit," never
  as a guarantee of getting hired or an interview.