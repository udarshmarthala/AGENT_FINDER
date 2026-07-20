"""Score jobs against a parsed resume.

All similarity computation lives here — never inline in other modules.

Sub-scores (each 0.0–1.0):
  skill_overlap  — fraction of resume skills found in job description
  role_similarity — TF-IDF cosine between resume text and job title+description
  seniority_fit  — penalty when job level mismatches resume seniority
"""

from __future__ import annotations

import re
from dataclasses import dataclass

from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity

from .resume_parser import ResumeData

_SENIOR_JOB_RE = re.compile(
    r"\b(senior|staff|principal|lead|sr\.?|director)\b", re.IGNORECASE
)
_JUNIOR_JOB_RE = re.compile(
    r"\b(junior|associate|jr\.?|entry.?level|intern)\b", re.IGNORECASE
)


@dataclass
class JobScore:
    job: dict
    skill_overlap: float
    role_similarity: float
    seniority_fit: float
    total: float


def _skill_overlap(resume_skills: list[str], job_text: str) -> float:
    if not resume_skills:
        return 0.0
    lower = job_text.lower()
    matched = sum(1 for skill in resume_skills if skill in lower)
    return matched / len(resume_skills)


def _seniority_fit(resume_seniority: str, job_title: str, job_description: str) -> float:
    text = f"{job_title} {job_description}"
    job_is_senior = bool(_SENIOR_JOB_RE.search(text))
    job_is_junior = bool(_JUNIOR_JOB_RE.search(text))

    if resume_seniority == "senior":
        if job_is_junior:
            return 0.4   # underqualified role
        return 1.0
    if resume_seniority == "junior":
        if job_is_senior:
            return 0.3   # overqualified requirement
        return 1.0
    # mid — slight penalty for polar extremes only
    if job_is_junior:
        return 0.75
    return 1.0


def score_jobs(resume: ResumeData, jobs: list[dict]) -> list[JobScore]:
    """Return a JobScore for every job, computing all three sub-scores."""
    if not jobs:
        return []

    # Build TF-IDF corpus: resume text + all job texts
    resume_doc = resume["text"]
    job_docs = [
        f"{j['title']} {j['description']}" for j in jobs
    ]
    corpus = [resume_doc] + job_docs

    vectorizer = TfidfVectorizer(
        stop_words="english",
        max_features=8000,
        ngram_range=(1, 2),
        sublinear_tf=True,
    )
    tfidf = vectorizer.fit_transform(corpus)
    resume_vec = tfidf[0]
    job_vecs = tfidf[1:]

    similarities = cosine_similarity(resume_vec, job_vecs).flatten()

    scores: list[JobScore] = []
    for i, job in enumerate(jobs):
        skill = _skill_overlap(resume["skills"], f"{job['title']} {job['description']}")
        role_sim = float(similarities[i])
        seniority = _seniority_fit(
            resume["seniority"], job["title"], job["description"]
        )
        # Weighted total: skill overlap is highest weight
        total = 0.50 * skill + 0.30 * role_sim + 0.20 * seniority
        scores.append(
            JobScore(
                job=job,
                skill_overlap=round(skill, 3),
                role_similarity=round(role_sim, 3),
                seniority_fit=round(seniority, 3),
                total=round(total, 3),
            )
        )

    return scores
