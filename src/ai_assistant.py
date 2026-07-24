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


def explain_fit(
    resume_text: str,
    job_title: str,
    job_company: str,
    job_description: str,
    skill_overlap: float,
    role_similarity: float,
    seniority_fit: float,
) -> str:
    """Return a concise explanation of why this resume fits this job.

    Uses prompt caching on the resume text — repeated calls for the same
    resume (different jobs) hit the cache after the first request.
    """
    client = _get_client()

    system = [
        {
            "type": "text",
            "text": (
                "You are a career coach helping candidates understand their fit "
                "for job postings. Be direct and specific. Focus on concrete "
                "evidence from the resume — skills, experience, seniority level. "
                "Never use filler phrases. Maximum 3 short paragraphs."
            ),
        },
        {
            "type": "text",
            "text": f"RESUME:\n{resume_text}",
            "cache_control": {"type": "ephemeral"},  # cache resume across jobs
        },
    ]

    user_msg = (
        f"Job: {job_title} at {job_company}\n\n"
        f"Description: {job_description[:1500]}\n\n"
        f"Match scores — Skill overlap: {skill_overlap:.0%}, "
        f"Role similarity: {role_similarity:.0%}, "
        f"Seniority fit: {seniority_fit:.0%}\n\n"
        "Explain in 2-3 short paragraphs why this candidate is or isn't "
        "a strong fit. Reference specific skills and experience from the resume."
    )

    response = client.messages.create(
        model=_MODEL,
        max_tokens=512,
        thinking={"type": "adaptive"},
        system=system,
        messages=[{"role": "user", "content": user_msg}],
    )

    return next(
        (block.text for block in response.content if block.type == "text"), ""
    )


def stream_cover_letter(
    resume_text: str,
    job_title: str,
    job_company: str,
    job_description: str,
):
    """Stream a cover letter as text chunks.

    Yields str chunks. Caller wraps in SSE or collects into string.
    Uses prompt caching on resume, streaming for long output.
    """
    client = _get_client()

    system = [
        {
            "type": "text",
            "text": (
                "You are an expert career coach and professional writer. "
                "Write compelling, personalized cover letters that highlight "
                "genuine alignment between the candidate's background and the role. "
                "Be specific — reference real skills and experience from the resume. "
                "Never use generic filler phrases like 'I am excited to apply' or "
                "'I would be a great fit'. Write 3 tight paragraphs: hook, evidence, close."
            ),
        },
        {
            "type": "text",
            "text": f"RESUME:\n{resume_text}",
            "cache_control": {"type": "ephemeral"},
        },
    ]

    user_msg = (
        f"Write a cover letter for this job:\n\n"
        f"Title: {job_title}\n"
        f"Company: {job_company}\n"
        f"Description: {job_description[:2000]}\n\n"
        "Write exactly 3 paragraphs. Use first person. Do not include date, address, "
        "or 'Dear Hiring Manager' — start directly with the opening paragraph."
    )

    with client.messages.stream(
        model=_MODEL,
        max_tokens=1024,
        thinking={"type": "adaptive"},
        system=system,
        messages=[{"role": "user", "content": user_msg}],
    ) as stream:
        for text in stream.text_stream:
            yield text
