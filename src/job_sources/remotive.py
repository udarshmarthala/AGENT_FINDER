"""Fetch remote jobs from Remotive public API (no key required)."""

from __future__ import annotations

import logging

import requests

_BASE_URL = "https://remotive.com/api/remote-jobs"
logger = logging.getLogger(__name__)


def fetch_jobs(query: str, location: str = "remote") -> list[dict]:
    """Return jobs matching *query* from Remotive.

    Schema per job: {title, company, location, description, url, posted_date, source}
    """
    try:
        resp = requests.get(
            _BASE_URL,
            params={"search": query, "limit": 50},
            timeout=10,
        )
        resp.raise_for_status()
    except requests.RequestException as exc:
        logger.error("remotive fetch error: %s", exc)
        return []

    raw = resp.json().get("jobs", [])
    if not raw:
        logger.warning("remotive returned 0 results for query=%r", query)
        return []

    jobs = []
    for job in raw:
        jobs.append(
            {
                "title": job.get("title", ""),
                "company": job.get("company_name", ""),
                "location": job.get("candidate_required_location") or "remote",
                "description": job.get("description", ""),
                "url": job.get("url", ""),
                "posted_date": job.get("publication_date", ""),
                "source": "remotive",
            }
        )

    return jobs
