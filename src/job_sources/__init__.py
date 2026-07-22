"""Aggregate job listings from all auto-discovered sources.

Extension point: drop any .py file in this package that exposes

    fetch_jobs(query: str, location: str) -> list[dict]

and it will be discovered and run automatically. No registration needed.
"""

from __future__ import annotations

import importlib
import logging
import pkgutil
from concurrent.futures import ThreadPoolExecutor, as_completed
from typing import Callable

logger = logging.getLogger(__name__)


def _discover_sources() -> list[tuple[str, Callable[..., list[dict]]]]:
    """Scan this package for modules that expose fetch_jobs."""
    sources: list[tuple[str, Callable]] = []
    package = __name__  # "src.job_sources"

    for module_info in pkgutil.iter_modules(__path__):
        name = module_info.name
        try:
            mod = importlib.import_module(f"{package}.{name}")
        except Exception as exc:
            logger.error("failed to import source module %r: %s", name, exc)
            continue

        fn = getattr(mod, "fetch_jobs", None)
        if callable(fn):
            sources.append((name, fn))
        else:
            logger.debug("skipping %r — no fetch_jobs found", name)

    return sources


def fetch_all(query: str, location: str = "remote") -> list[dict]:
    """Fetch from all discovered sources concurrently and merge results."""
    sources = _discover_sources()
    if not sources:
        logger.warning("no job sources discovered in %s", __path__)
        return []

    results: list[dict] = []
    errors: list[str] = []

    with ThreadPoolExecutor(max_workers=len(sources)) as pool:
        future_to_name = {
            pool.submit(fn, query, location): name
            for name, fn in sources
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
