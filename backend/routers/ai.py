"""AI endpoints: POST /api/explain, GET /api/cover-letter (SSE stream)."""

from __future__ import annotations

from fastapi import APIRouter, HTTPException
from fastapi.responses import StreamingResponse
from pydantic import BaseModel

from src import ai_assistant

router = APIRouter()


class ExplainRequest(BaseModel):
    resume_text: str
    job_title: str
    job_company: str
    job_description: str
    skill_overlap: float
    role_similarity: float
    seniority_fit: float


@router.post("/explain")
async def explain(req: ExplainRequest) -> dict:
    """Return an AI explanation of why this resume fits this job."""
    try:
        text = ai_assistant.explain_fit(
            resume_text=req.resume_text,
            job_title=req.job_title,
            job_company=req.job_company,
            job_description=req.job_description,
            skill_overlap=req.skill_overlap,
            role_similarity=req.role_similarity,
            seniority_fit=req.seniority_fit,
        )
        return {"explanation": text}
    except Exception as exc:
        raise HTTPException(status_code=502, detail=str(exc)) from exc


class CoverLetterRequest(BaseModel):
    resume_text: str
    job_title: str
    job_company: str
    job_description: str


@router.post("/cover-letter")
async def cover_letter(req: CoverLetterRequest) -> StreamingResponse:
    """Stream a cover letter as Server-Sent Events."""

    def _sse_generator():
        try:
            for chunk in ai_assistant.stream_cover_letter(
                resume_text=req.resume_text,
                job_title=req.job_title,
                job_company=req.job_company,
                job_description=req.job_description,
            ):
                # SSE format: data: <chunk>\n\n
                safe = chunk.replace("\n", "\\n")
                yield f"data: {safe}\n\n"
        except Exception as exc:
            yield f"event: error\ndata: {exc}\n\n"
        yield "event: done\ndata: [DONE]\n\n"

    return StreamingResponse(
        _sse_generator(),
        media_type="text/event-stream",
        headers={"Cache-Control": "no-cache", "X-Accel-Buffering": "no"},
    )
