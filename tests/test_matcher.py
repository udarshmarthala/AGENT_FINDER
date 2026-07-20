"""Unit tests for matcher.py scoring logic."""

from __future__ import annotations

import pytest

from src.matcher import JobScore, _skill_overlap, _seniority_fit, score_jobs
from src.resume_parser import ResumeData


# ── _skill_overlap ─────────────────────────────────────────────────────────────

def test_skill_overlap_full_match():
    assert _skill_overlap(["python", "react"], "We need python and react developers") == 1.0


def test_skill_overlap_partial():
    result = _skill_overlap(["python", "react", "aws"], "python role, no frontend")
    assert result == pytest.approx(1 / 3)


def test_skill_overlap_no_match():
    assert _skill_overlap(["rust"], "We love python and java") == 0.0


def test_skill_overlap_empty_skills():
    assert _skill_overlap([], "python developer") == 0.0


# ── _seniority_fit ─────────────────────────────────────────────────────────────

def test_senior_resume_senior_job():
    assert _seniority_fit("senior", "Senior Python Engineer", "") == 1.0


def test_senior_resume_junior_job():
    assert _seniority_fit("senior", "Junior Developer", "") < 1.0


def test_junior_resume_senior_job():
    assert _seniority_fit("junior", "Staff Engineer", "") < 1.0


def test_junior_resume_junior_job():
    assert _seniority_fit("junior", "Associate Developer", "") == 1.0


def test_mid_resume_neutral_job():
    assert _seniority_fit("mid", "Software Engineer", "") == 1.0


# ── score_jobs ─────────────────────────────────────────────────────────────────

def _make_resume(**overrides) -> ResumeData:
    base: ResumeData = {
        "text": "Python developer with 5 years experience in AWS and PostgreSQL.",
        "skills": ["python", "aws", "postgresql"],
        "seniority": "mid",
        "years_experience": 5,
        "role_hints": ["software engineer"],
    }
    return {**base, **overrides}


def _make_job(**overrides) -> dict:
    base = {
        "title": "Backend Engineer",
        "company": "Acme",
        "location": "remote",
        "description": "Looking for Python and AWS experience.",
        "url": "https://example.com/job/1",
        "posted_date": "2026-07-01",
        "source": "test",
    }
    return {**base, **overrides}


def test_score_jobs_returns_one_per_job():
    resume = _make_resume()
    jobs = [_make_job(), _make_job(url="https://example.com/job/2", title="Data Engineer")]
    scores = score_jobs(resume, jobs)
    assert len(scores) == 2


def test_score_jobs_empty_jobs():
    assert score_jobs(_make_resume(), []) == []


def test_score_jobs_total_in_range():
    resume = _make_resume()
    jobs = [_make_job()]
    scores = score_jobs(resume, jobs)
    assert 0.0 <= scores[0].total <= 1.0


def test_score_jobs_relevant_job_beats_irrelevant():
    resume = _make_resume(skills=["python", "aws"])
    relevant = _make_job(
        url="https://example.com/relevant",
        description="Senior Python developer AWS cloud infrastructure.",
    )
    irrelevant = _make_job(
        url="https://example.com/irrelevant",
        title="Graphic Designer",
        description="Photoshop Illustrator Adobe creative suite.",
    )
    scores = score_jobs(resume, [relevant, irrelevant])
    score_map = {s.job["url"]: s.total for s in scores}
    assert score_map["https://example.com/relevant"] > score_map["https://example.com/irrelevant"]


def test_score_jobs_all_fields_present():
    scores = score_jobs(_make_resume(), [_make_job()])
    s = scores[0]
    assert isinstance(s, JobScore)
    assert hasattr(s, "skill_overlap")
    assert hasattr(s, "role_similarity")
    assert hasattr(s, "seniority_fit")
    assert hasattr(s, "total")
