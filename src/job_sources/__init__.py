"""Aggregate job listings from all configured sources."""

from __future__ import annotations

import logging
from concurrent.futures import ThreadPoolExecutor, as_completed
from typing import Callable

from . import adzuna, remoteok, remotive, usajobs

logger = logging.getLogger(__name__)

_ALL_SOURCES: list[tuple[str, Callable[..., list[dict]]]] = [
    ("remotive", remotive.fetch_jobs),
    ("remoteok", remoteok.fetch_jobs),
    ("adzuna", adzuna.fetch_jobs),
    ("usajobs", usajobs.fetch_jobs),
]


def fetch_all(query: str, location: str = "remote") -> list[dict]:
    """Fetch from all enabled sources concurrently and merge results."""
    results: list[dict] = []
    errors: list[str] = []

    with ThreadPoolExecutor(max_workers=len(_ALL_SOURCES)) as pool:
        future_to_name = {
            pool.submit(fn, query, location): name
            for name, fn in _ALL_SOURCES
        }
        for future in as_completed(future_to_name):
            name = future_to_name[future]
            try:
                jobs = future.result()
                logger.info("%s returned %d jobs", name, len(jobs))
                results.extend(jobs)
            except Exception as exc:
                errors.append(name)
                logger.error("%s raised: %s", name, exc)

    if errors:
        logger.warning("sources that errored: %s", ", ".join(errors))

    return results
