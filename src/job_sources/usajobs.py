"""Fetch jobs from USAJobs API (requires free API key)."""

from __future__ import annotations

import logging
import os

import requests

logger = logging.getLogger(__name__)

_BASE_URL = "https://data.usajobs.gov/api/search"


def _get_credentials() -> tuple[str, str]:
    """Return (api_key, user_agent) from env; empty strings if not set."""
    return os.getenv("USAJOBS_API_KEY", ""), os.getenv("USAJOBS_USER_AGENT", "")


def _build_headers(api_key: str, user_agent: str) -> dict:
    return {
        "Authorization-Key": api_key,
        "User-Agent": user_agent,
        "Host": "data.usajobs.gov",
    }


def _build_params(query: str, location: str) -> dict:
    params: dict = {
        "Keyword": query,
        "ResultsPerPage": 50,
        "RemoteIndicator": "True" if location.lower() == "remote" else "False",
    }
    if location.lower() not in ("remote", ""):
        params["LocationName"] = location
    return params


def _get_raw(api_key: str, user_agent: str, query: str, location: str) -> list:
    try:
        resp = requests.get(
            _BASE_URL,
            params=_build_params(query, location),
            headers=_build_headers(api_key, user_agent),
            timeout=10,
        )
        resp.raise_for_status()
    except requests.RequestException as exc:
        logger.error("usajobs fetch error: %s", exc)
        return []
    items = resp.json().get("SearchResult", {}).get("SearchResultItems", [])
    if not items:
        logger.warning("usajobs returned 0 results for query=%r", query)
    return items


def _parse(items: list, location: str) -> list[dict]:
    jobs = []
    for item in items:
        mv = item.get("MatchedObjectDescriptor", {})
        locs = mv.get("PositionLocation", [{}])
        loc_str = locs[0].get("CityName", "") if locs else ""
        jobs.append({
            "title": mv.get("PositionTitle", ""),
            "company": mv.get("OrganizationName", ""),
            "location": loc_str or location,
            "description": mv.get("QualificationSummary", ""),
            "url": mv.get("PositionURI", ""),
            "posted_date": mv.get("PublicationStartDate", ""),
            "source": "usajobs",
        })
    return jobs


def fetch_jobs(query: str, location: str = "remote") -> list[dict]:
    """Return jobs matching *query* from USAJobs.

    Reads USAJOBS_API_KEY and USAJOBS_USER_AGENT from environment.
    Schema: {title, company, location, description, url, posted_date, source}
    """
    api_key, user_agent = _get_credentials()
    if not api_key or not user_agent:
        logger.warning("usajobs: USAJOBS_API_KEY or USAJOBS_USER_AGENT not set — skipping")
        return []
    raw = _get_raw(api_key, user_agent, query, location)
    return _parse(raw, location)
