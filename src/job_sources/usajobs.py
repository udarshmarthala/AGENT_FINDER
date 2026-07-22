"""Fetch jobs from USAJobs API (requires free API key)."""

from __future__ import annotations

import logging
import os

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
