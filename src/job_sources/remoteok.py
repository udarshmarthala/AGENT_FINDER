"""Fetch remote jobs from RemoteOK public API (no key required)."""

from __future__ import annotations

import logging

import requests

_BASE_URL = "https://remoteok.com/api"
logger = logging.getLogger(__name__)


def fetch_jobs(query: str, location: str = "remote") -> list[dict]:
    """Return jobs matching *query* from RemoteOK.

    Schema per job: {title, company, location, description, url, posted_date, source}
    """
    try:
        resp = requests.get(
            _BASE_URL,
            params={"tag": query},
            headers={"User-Agent": "jobmatch-cli/1.0"},
            timeout=10,
        )
        resp.raise_for_status()
    except requests.RequestException as exc:
        logger.error("remoteok fetch error: %s", exc)
        return []

    raw = resp.json()
    # First element is a metadata object — skip it
    if isinstance(raw, list) and raw:
        raw = raw[1:]

    if not raw:
        logger.warning("remoteok returned 0 results for query=%r", query)
        return []

    jobs = []
    for job in raw:
        if not isinstance(job, dict):
            continue
        tags = " ".join(job.get("tags") or [])
        jobs.append(
            {
                "title": job.get("position", ""),
                "company": job.get("company", ""),
                "location": job.get("location") or "remote",
                "description": f"{job.get('description', '')} {tags}".strip(),
                "url": job.get("url", ""),
                "posted_date": job.get("date", ""),
                "source": "remoteok",
            }
        )

    return jobs
