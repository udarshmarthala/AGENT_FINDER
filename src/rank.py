"""Sort and deduplicate scored jobs for final output."""

from __future__ import annotations

from .matcher import JobScore


def rank(scores: list[JobScore], top_n: int = 20) -> list[JobScore]:
    """Return top_n results sorted by total score descending, deduped by URL."""
    seen_urls: set[str] = set()
    unique: list[JobScore] = []
    for s in scores:
        url = s.job.get("url", "")
        if url and url in seen_urls:
            continue
        seen_urls.add(url)
        unique.append(s)

    unique.sort(key=lambda s: s.total, reverse=True)
    return unique[:top_n]
