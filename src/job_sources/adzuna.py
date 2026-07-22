"""Fetch jobs from Adzuna API (requires free API key)."""

from __future__ import annotations

import logging
import os

logger = logging.getLogger(__name__)

_BASE_URL = "https://api.adzuna.com/v1/api/jobs/{country}/search/1"


def _get_credentials() -> tuple[str, str]:
    """Return (app_id, api_key) from env; empty strings if not set."""
    return os.getenv("ADZUNA_APP_ID", ""), os.getenv("ADZUNA_API_KEY", "")
