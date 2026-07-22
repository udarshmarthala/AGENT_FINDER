"""Fetch jobs from USAJobs API (requires free API key)."""

from __future__ import annotations

import logging

logger = logging.getLogger(__name__)

_BASE_URL = "https://data.usajobs.gov/api/search"
