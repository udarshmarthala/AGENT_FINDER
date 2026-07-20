"""Unit tests for rank.py."""

from __future__ import annotations

from src.matcher import JobScore
from src.rank import rank


def _make_score(url: str, total: float) -> JobScore:
    return JobScore(
        job={"url": url, "title": "Eng", "company": "Co", "source": "test",
             "location": "remote", "description": "", "posted_date": ""},
        skill_overlap=0.5,
        role_similarity=0.5,
        seniority_fit=1.0,
        total=total,
    )


def test_rank_sorted_descending():
    scores = [_make_score("a", 0.4), _make_score("b", 0.9), _make_score("c", 0.6)]
    result = rank(scores)
    totals = [s.total for s in result]
    assert totals == sorted(totals, reverse=True)


def test_rank_deduplicates_by_url():
    scores = [_make_score("same-url", 0.8), _make_score("same-url", 0.7)]
    result = rank(scores)
    assert len(result) == 1


def test_rank_respects_top_n():
    scores = [_make_score(f"url{i}", 1.0 - i * 0.1) for i in range(10)]
    result = rank(scores, top_n=3)
    assert len(result) == 3


def test_rank_empty_input():
    assert rank([]) == []
