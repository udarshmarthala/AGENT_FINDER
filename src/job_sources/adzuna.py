"""Fetch jobs from Adzuna API (requires free API key)."""

from __future__ import annotations

import logging
import os

import requests

logger = logging.getLogger(__name__)

_BASE_URL = "https://api.adzuna.com/v1/api/jobs/{country}/search/1"


def _get_credentials() -> tuple[str, str]:
    """Return (app_id, api_key) from env; empty strings if not set."""
    return os.getenv("ADZUNA_APP_ID", ""), os.getenv("ADZUNA_API_KEY", "")


def _build_params(app_id: str, api_key: str, query: str, location: str) -> dict:
    params: dict = {
        "app_id": app_id,
        "app_key": api_key,
        "results_per_page": 50,
        "what": query,
        "content-type": "application/json",
    }
    if location and location.lower() != "remote":
        params["where"] = location
    return params


def _get_raw(app_id: str, api_key: str, query: str, location: str) -> list:
    url = _BASE_URL.format(country="us")
    params = _build_params(app_id, api_key, query, location)
    try:
        resp = requests.get(url, params=params, timeout=10)
        resp.raise_for_status()
    except requests.RequestException as exc:
        logger.error("adzuna fetch error: %s", exc)
        return []
    raw = resp.json().get("results", [])
    if not raw:
        logger.warning("adzuna returned 0 results for query=%r", query)
    return raw


def _parse(raw: list, location: str) -> list[dict]:
    jobs = []
    for job in raw:
        company = ""
        if isinstance(job.get("company"), dict):
            company = job["company"].get("display_name", "")
        loc = ""
        if isinstance(job.get("location"), dict):
            areas = job["location"].get("area", [])
            loc = ", ".join(areas) if areas else ""
        jobs.append({
            "title": job.get("title", ""),
            "company": company,
            "location": loc or location,
            "description": job.get("description", ""),
            "url": job.get("redirect_url", ""),
            "posted_date": job.get("created", ""),
            "source": "adzuna",
        })
    return jobs


def fetch_jobs(query: str, location: str = "remote") -> list[dict]:
    """Return jobs matching *query* from Adzuna.

    Reads ADZUNA_APP_ID and ADZUNA_API_KEY from environment.
    Schema: {title, company, location, description, url, posted_date, source}
    """
    app_id, api_key = _get_credentials()
    if not app_id or not api_key:
        logger.warning("adzuna: ADZUNA_APP_ID or ADZUNA_API_KEY not set — skipping")
        return []
    raw = _get_raw(app_id, api_key, query, location)
    return _parse(raw, location)
