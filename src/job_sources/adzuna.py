"""Fetch jobs from Adzuna API (requires free API key)."""

from __future__ import annotations

import logging

logger = logging.getLogger(__name__)

_BASE_URL = "https://api.adzuna.com/v1/api/jobs/{country}/search/1"
