"""Aggregate job listings from all configured sources."""

from __future__ import annotations

import logging
from concurrent.futures import ThreadPoolExecutor, as_completed
from typing import Callable

from . import remoteok, remotive

logger = logging.getLogger(__name__)

# Sources that don't need API keys — always enabled
_FREE_SOURCES: list[tuple[str, Callable[..., list[dict]]]] = [
    ("remotive", remotive.fetch_jobs),
    ("remoteok", remoteok.fetch_jobs),
]


def fetch_all(query: str, location: str = "remote") -> list[dict]:
    """Fetch from all enabled sources concurrently and merge results."""
    results: list[dict] = []
    errors: list[str] = []

    with ThreadPoolExecutor(max_workers=len(_FREE_SOURCES)) as pool:
        future_to_name = {
            pool.submit(fn, query, location): name
            for name, fn in _FREE_SOURCES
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
