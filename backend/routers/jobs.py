"""POST /api/match — upload resume, get ranked job matches."""

from __future__ import annotations

import tempfile
from pathlib import Path

from fastapi import APIRouter, File, Form, HTTPException, UploadFile
from fastapi.responses import JSONResponse

from src import job_sources
from src.matcher import score_jobs
from src.rank import rank
from src.resume_parser import parse

router = APIRouter()


@router.post("/match")
async def match(
    resume: UploadFile = File(..., description="PDF resume"),
    role: str = Form(default="software engineer"),
    location: str = Form(default="remote"),
    top: int = Form(default=20),
) -> JSONResponse:
    if resume.content_type not in ("application/pdf", "application/octet-stream"):
        raise HTTPException(status_code=422, detail="Resume must be a PDF file.")

    # Write upload to temp file — pdfplumber needs a real path
    with tempfile.NamedTemporaryFile(suffix=".pdf", delete=False) as tmp:
        tmp.write(await resume.read())
        tmp_path = Path(tmp.name)

    try:
        resume_data = parse(tmp_path)
    except Exception as exc:
        raise HTTPException(status_code=400, detail=f"Could not parse resume: {exc}") from exc
    finally:
        tmp_path.unlink(missing_ok=True)

    jobs = job_sources.fetch_all(role, location)
    if not jobs:
        raise HTTPException(
            status_code=503,
            detail="No jobs returned from any source. Check API keys or network.",
        )

    scores = score_jobs(resume_data, jobs)
    ranked = rank(scores, top_n=top)

    return JSONResponse(
        content={
            "resume": {
                "skills": resume_data["skills"],
                "seniority": resume_data["seniority"],
                "years_experience": resume_data["years_experience"],
                "role_hints": resume_data["role_hints"],
                "resume_text": resume_data["text"],
            },
            "results": [
                {
                    "title": s.job["title"],
                    "company": s.job["company"],
                    "location": s.job["location"],
                    "url": s.job["url"],
                    "source": s.job["source"],
                    "posted_date": s.job["posted_date"],
                    "description": s.job.get("description", ""),
                    "scores": {
                        "skill_overlap": s.skill_overlap,
                        "role_similarity": s.role_similarity,
                        "seniority_fit": s.seniority_fit,
                        "total": s.total,
                    },
                }
                for s in ranked
            ],
        }
    )


@router.get("/health")
async def health() -> dict:
    return {"status": "ok"}
