"""AI-powered job application assistant using Claude.

Two features:
  explain_fit   — why this resume matches this job (prompt-cached resume)
  cover_letter  — streaming cover letter tailored to resume + job
"""

from __future__ import annotations

import anthropic

_MODEL = "claude-opus-4-7"

# Module-level client — created once, reused across requests
_client: anthropic.Anthropic | None = None


def _get_client() -> anthropic.Anthropic:
    global _client
    if _client is None:
        _client = anthropic.Anthropic()  # reads ANTHROPIC_API_KEY from env
    return _client
