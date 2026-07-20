"""Extract structured data from a PDF resume."""

from __future__ import annotations

import re
from pathlib import Path
from typing import TypedDict

import pdfplumber
import spacy

# Curated fallback skill list used when spaCy NER misses tokens
_SKILL_KEYWORDS: set[str] = {
    "python", "javascript", "typescript", "java", "go", "rust", "c++", "c#",
    "ruby", "php", "swift", "kotlin", "scala", "r",
    "react", "vue", "angular", "next.js", "nuxt", "svelte",
    "node.js", "django", "flask", "fastapi", "spring", "rails",
    "postgresql", "mysql", "sqlite", "mongodb", "redis", "elasticsearch",
    "aws", "gcp", "azure", "docker", "kubernetes", "terraform", "ansible",
    "git", "ci/cd", "graphql", "rest", "grpc", "kafka", "rabbitmq",
    "pytorch", "tensorflow", "scikit-learn", "pandas", "numpy",
    "sql", "bash", "linux", "nginx", "spark", "airflow",
}

_SENIOR_SIGNALS = re.compile(
    r"\b(senior|staff|principal|lead|architect|director|vp|head of|founding)\b",
    re.IGNORECASE,
)
_JUNIOR_SIGNALS = re.compile(
    r"\b(junior|associate|intern|entry.?level|new grad|graduate)\b",
    re.IGNORECASE,
)
_YEARS_PATTERN = re.compile(r"(\d+)\+?\s*years?\s+(?:of\s+)?experience", re.IGNORECASE)


class ResumeData(TypedDict):
    text: str
    skills: list[str]
    seniority: str       # "junior" | "mid" | "senior"
    years_experience: int | None
    role_hints: list[str]


def _extract_text(pdf_path: str | Path) -> str:
    with pdfplumber.open(pdf_path) as pdf:
        pages = [page.extract_text() or "" for page in pdf.pages]
    return "\n".join(pages)


def _extract_skills_spacy(text: str, nlp: spacy.language.Language) -> list[str]:
    doc = nlp(text)
    skills: set[str] = set()
    for ent in doc.ents:
        if ent.label_ in {"ORG", "PRODUCT", "GPE", "LANGUAGE"}:
            token = ent.text.strip().lower()
            if token in _SKILL_KEYWORDS:
                skills.add(token)
    return sorted(skills)


def _extract_skills_keywords(text: str) -> list[str]:
    lower = text.lower()
    return sorted(skill for skill in _SKILL_KEYWORDS if skill in lower)


def _detect_seniority(text: str) -> tuple[str, int | None]:
    years_match = _YEARS_PATTERN.search(text)
    years = int(years_match.group(1)) if years_match else None

    if _SENIOR_SIGNALS.search(text):
        return "senior", years
    if _JUNIOR_SIGNALS.search(text):
        return "junior", years
    if years is not None:
        if years >= 5:
            return "senior", years
        if years >= 2:
            return "mid", years
        return "junior", years
    return "mid", None


def _extract_role_hints(text: str, nlp: spacy.language.Language) -> list[str]:
    doc = nlp(text[:2000])  # focus on top of resume for role context
    role_tokens = [
        chunk.text.strip()
        for chunk in doc.noun_chunks
        if any(
            kw in chunk.text.lower()
            for kw in ("engineer", "developer", "scientist", "analyst", "manager", "designer")
        )
    ]
    seen: set[str] = set()
    unique = []
    for t in role_tokens:
        key = t.lower()
        if key not in seen:
            seen.add(key)
            unique.append(t)
    return unique[:5]


def parse(pdf_path: str | Path) -> ResumeData:
    text = _extract_text(pdf_path)

    try:
        nlp = spacy.load("en_core_web_sm")
        skills = _extract_skills_spacy(text, nlp) or _extract_skills_keywords(text)
        role_hints = _extract_role_hints(text, nlp)
    except OSError:
        # spaCy model not installed — graceful degradation
        skills = _extract_skills_keywords(text)
        role_hints = []

    seniority, years = _detect_seniority(text)

    return ResumeData(
        text=text,
        skills=skills,
        seniority=seniority,
        years_experience=years,
        role_hints=role_hints,
    )
