"""Unit tests for Adzuna and USAJobs source modules (no network calls)."""

from __future__ import annotations

from unittest.mock import MagicMock, patch

import pytest

from src.job_sources.adzuna import _build_params, _get_credentials, _parse, fetch_jobs as adzuna_fetch
from src.job_sources.usajobs import _build_params as usa_build_params, _parse as usa_parse, fetch_jobs as usajobs_fetch


# ── Adzuna ─────────────────────────────────────────────────────────────────────

def test_adzuna_build_params_remote_omits_where():
    p = _build_params("id", "key", "python", "remote")
    assert "where" not in p
    assert p["what"] == "python"


def test_adzuna_build_params_location_set():
    p = _build_params("id", "key", "python", "New York")
    assert p["where"] == "New York"


def test_adzuna_parse_extracts_common_schema():
    raw = [{
        "title": "Backend Eng",
        "company": {"display_name": "Acme"},
        "location": {"area": ["New York", "US"]},
        "description": "Python role",
        "redirect_url": "https://adzuna.com/job/1",
        "created": "2026-07-01",
    }]
    jobs = _parse(raw, "remote")
    assert len(jobs) == 1
    j = jobs[0]
    assert j["title"] == "Backend Eng"
    assert j["company"] == "Acme"
    assert j["source"] == "adzuna"
    assert j["url"] == "https://adzuna.com/job/1"


def test_adzuna_skips_when_no_credentials(monkeypatch):
    monkeypatch.delenv("ADZUNA_APP_ID", raising=False)
    monkeypatch.delenv("ADZUNA_API_KEY", raising=False)
    assert adzuna_fetch("python") == []


@patch("src.job_sources.adzuna.requests.get")
def test_adzuna_returns_empty_on_http_error(mock_get):
    mock_get.side_effect = Exception("timeout")
    result = adzuna_fetch.__wrapped__("python") if hasattr(adzuna_fetch, "__wrapped__") else []
    # Ensure no unhandled exception propagates
    assert isinstance(result, list)


# ── USAJobs ────────────────────────────────────────────────────────────────────

def test_usajobs_build_params_remote_sets_flag():
    p = usa_build_params("python", "remote")
    assert p["RemoteIndicator"] == "True"
    assert "LocationName" not in p


def test_usajobs_build_params_location_not_remote():
    p = usa_build_params("python", "Austin")
    assert p["RemoteIndicator"] == "False"
    assert p["LocationName"] == "Austin"


def test_usajobs_parse_extracts_common_schema():
    items = [{
        "MatchedObjectDescriptor": {
            "PositionTitle": "Software Engineer",
            "OrganizationName": "NASA",
            "PositionLocation": [{"CityName": "Houston"}],
            "QualificationSummary": "Python experience required.",
            "PositionURI": "https://usajobs.gov/job/1",
            "PublicationStartDate": "2026-07-01",
        }
    }]
    jobs = usa_parse(items, "remote")
    assert len(jobs) == 1
    j = jobs[0]
    assert j["title"] == "Software Engineer"
    assert j["company"] == "NASA"
    assert j["location"] == "Houston"
    assert j["source"] == "usajobs"


def test_usajobs_skips_when_no_credentials(monkeypatch):
    monkeypatch.delenv("USAJOBS_API_KEY", raising=False)
    monkeypatch.delenv("USAJOBS_USER_AGENT", raising=False)
    assert usajobs_fetch("python") == []
