
import json
import os
from contextlib import asynccontextmanager
from pathlib import Path
from time import perf_counter
from uuid import uuid4

from fastapi import FastAPI, Request
from pydantic import (
    BaseModel,
    ConfigDict,
    Field,
    StrictStr,
    field_validator,
    model_validator,
)

from src.matcher.ranking.hybrid_matcher import (
    calculate_skill_coverage,
    create_tfidf_vectorizer,
    load_ranking_config,
    rank_candidate,
)
from src.matcher.safety.guardrails import sanitize_resume_text
from src.matcher.taxonomy.normalizer import load_taxonomy

MODEL_VERSION = "hybrid-v1.0"
MATCHER_MODE = os.getenv("MATCHER_MODE", "hybrid").lower()

if MATCHER_MODE not in {"hybrid", "deterministic_only"}:
    raise ValueError(
        "MATCHER_MODE must be 'hybrid' or 'deterministic_only'."
    )


def load_tfidf_corpus():
    """Load candidate and job text for TF-IDF initialization."""

    project_root = Path(__file__).resolve().parents[3]
    data_dir = project_root / "data" / "synthetic"

    with open(data_dir / "candidates.json", encoding="utf-8") as file:
        candidates = json.load(file)

    with open(data_dir / "jobs.json", encoding="utf-8") as file:
        jobs = json.load(file)

    corpus = []

    for candidate in candidates:
        corpus.append(candidate["resume_text"])

    for job in jobs:
        job_text = " ".join(
            [job["title"]] + job["required_skills"] + job["preferred_skills"]
        )
        corpus.append(job_text)

    return corpus


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Initialize ranking resources according to the selected mode."""

    app.state.matcher_mode = MATCHER_MODE
    app.state.ranking_config = load_ranking_config()
    app.state.taxonomy = load_taxonomy()

    if MATCHER_MODE == "hybrid":
        corpus = load_tfidf_corpus()
        app.state.vectorizer = create_tfidf_vectorizer(corpus)
    else:
        app.state.vectorizer = None

    yield


app = FastAPI(
    title="Resume Matching API",
    description="API for explainable candidate matching and skill-gap guidance.",
    version=MODEL_VERSION,
    lifespan=lifespan,
)


@app.get("/healthz")
async def health_check(request: Request):
    return {
        "status": "ok",
        "model_version": MODEL_VERSION,
        "matcher_mode": request.app.state.matcher_mode,
    }


class MatchRequest(BaseModel):
    model_config = ConfigDict(extra="forbid", strict=True)

    candidate_resume: StrictStr = Field(min_length=1, max_length=51200)
    candidate_years_exp: float = Field(ge=0, le=60, allow_inf_nan=False)
    job_title: StrictStr = Field(min_length=1, max_length=200)
    required_skills: list[StrictStr] = Field(max_length=100)
    preferred_skills: list[StrictStr] = Field(max_length=100)

    @field_validator("candidate_resume")
    @classmethod
    def validate_resume_size(cls, value):
        if len(value.encode("utf-8")) > 50 * 1024:
            raise ValueError("Resume text must not exceed 50 KB.")

        if not value.strip():
            raise ValueError("Resume text cannot be empty.")

        return value

    @field_validator("job_title")
    @classmethod
    def validate_job_title(cls, value):
        if not value.strip():
            raise ValueError("Job title cannot be empty.")

        return value

    @model_validator(mode="after")
    def validate_total_skills(self):
        total_skills = len(self.required_skills) + len(self.preferred_skills)

        if total_skills > 100:
            raise ValueError("Maximum 100 skills are allowed in total.")

        return self


class MatchResponse(BaseModel):
    score: float
    matched_required: list[str]
    missing_required: list[str]
    model_version: str
    matcher_mode: str
    latency_ms: float
    request_id: str


@app.post("/api/v1/match", response_model=MatchResponse)
async def match_candidate(payload: MatchRequest, request: Request):
    start_time = perf_counter()

    # Keep PII redaction and prompt-injection protection active in both modes.
    sanitized_resume = sanitize_resume_text(payload.candidate_resume)

    clean_resume = sanitized_resume["sanitized_text"].replace(
        "[REMOVED_INJECTION]", ""
    )

    if request.app.state.matcher_mode == "deterministic_only":
        # Emergency fallback: required-skill matching only.
        coverage, matched_skills, missing_skills = calculate_skill_coverage(
            [clean_resume],
            payload.required_skills,
        )

        result = {
            "final_score": round(coverage * 100, 2),
            "matched_required_skills": matched_skills,
            "missing_required_skills": missing_skills,
        }

    else:
        # Normal hybrid ranking.
        job_description = " ".join(
            [payload.job_title]
            + payload.required_skills
            + payload.preferred_skills
        )

        result = rank_candidate(
            resume_text=clean_resume,
            job_description=job_description,
            mandatory_skills=payload.required_skills,
            preferred_skills=payload.preferred_skills,
            candidate_years=payload.candidate_years_exp,
            required_years=0,
            vectorizer=request.app.state.vectorizer,
        )

    latency_ms = (perf_counter() - start_time) * 1000

    return MatchResponse(
        score=result["final_score"],
        matched_required=result["matched_required_skills"],
        missing_required=result["missing_required_skills"],
        model_version=MODEL_VERSION,
        matcher_mode=request.app.state.matcher_mode,
        latency_ms=round(latency_ms, 2),
        request_id=f"req_{uuid4().hex[:12]}",
    )
