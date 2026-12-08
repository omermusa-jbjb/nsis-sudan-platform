"""
Stateless FastAPI AI Microservice (`ai_service/main.py` - §5.3.2 & §5.9.2 Table 5.14):
منصة ذكاء المهارات الوطنية (National Skills Intelligence Platform - NSIS)
Exposes internal endpoints:
- POST /v1/gap
- POST /v1/match
- POST /v1/recommend/training
- GET  /v1/model/metrics
- GET  /v1/health
"""
import os
import sys
from pathlib import Path
from typing import Any
from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field

# Share the pure algorithmic engine module
BACKEND_DIR = Path(__file__).resolve().parent.parent / "backend"
if str(BACKEND_DIR) not in sys.path:
    sys.path.insert(0, str(BACKEND_DIR))

from matching.engine import (  # noqa: E402
    MODEL_VERSION,
    compute_skill_gap,
    evaluate_model_performance_and_leakage,
    match_candidate_to_vacancies,
    recommend_training_programs,
)

app = FastAPI(
    title="منصة ذكاء المهارات الوطنية (NSIS) — Stateless AI Service",
    version="1.2.0",
    description="محرك الذكاء الاصطناعي المستقل لحساب الفجوة المهارية والمطابقة المعايرة والتوصيات التدريبية وفحص دقة النموذج وعدم تسرب البيانات (§5.9.2 & §5.10)",
)

_AI_ALLOWED_ORIGINS = [
    o.strip()
    for o in os.environ.get("CORS_ALLOWED_ORIGINS", "http://127.0.0.1:8000,http://localhost:8000").split(",")
    if o.strip()
]
app.add_middleware(
    CORSMiddleware,
    allow_origins=_AI_ALLOWED_ORIGINS,
    allow_credentials=False,
    allow_methods=["GET", "POST"],
    allow_headers=["content-type"],
)


@app.middleware("http")
async def add_security_headers(request: Request, call_next):
    response = await call_next(request)
    response.headers["X-Content-Type-Options"] = "nosniff"
    response.headers["X-Frame-Options"] = "DENY"
    response.headers["Cache-Control"] = "no-store"
    return response


class GapRequest(BaseModel):
    candidate_skills: Any = Field(default_factory=dict)
    required_skills: Any = Field(default_factory=list)
    alert_threshold: float = 0.25


class MatchRequest(BaseModel):
    candidate: Any = Field(default_factory=dict)
    vacancies: Any = Field(default_factory=list)


class TrainingRecommendRequest(BaseModel):
    missing_skills: Any = Field(default_factory=list)
    programs: Any = Field(default_factory=list)
    candidate_region: str = ""


@app.get("/v1/health")
def health_check():
    return {
        "status": "ok",
        "platform": "منصة ذكاء المهارات الوطنية (NSIS)",
        "service": "stateless-ai-engine",
        "model_version": MODEL_VERSION,
        "calibration": "IsotonicRegression (Niculescu-Mizil & Caruana, 2005)",
        "p95_target_ms": 200,
    }


@app.get("/v1/model/metrics")
def api_model_metrics():
    return evaluate_model_performance_and_leakage()


@app.post("/v1/gap")
def api_compute_gap(payload: GapRequest):
    return compute_skill_gap(
        candidate_skills=payload.candidate_skills,
        required_skills=payload.required_skills,
        alert_threshold=payload.alert_threshold,
    )


@app.post("/v1/match")
def api_match_vacancies(payload: MatchRequest):
    matches = match_candidate_to_vacancies(
        sanitized_candidate=payload.candidate,
        vacancies=payload.vacancies,
    )
    return {"model_version": MODEL_VERSION, "results": matches}


@app.post("/v1/recommend/training")
def api_recommend_training(payload: TrainingRecommendRequest):
    recs = recommend_training_programs(
        missing_skills=payload.missing_skills,
        programs=payload.programs,
        candidate_region=payload.candidate_region,
    )
    return {"results": recs}
