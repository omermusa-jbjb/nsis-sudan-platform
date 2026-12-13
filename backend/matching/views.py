"""
Views and AI Service Client for `matching` App (§5.3.3, §5.9.1 Table 5.13, §5.10):
- AIClient: Calls Stateless FastAPI AI service with 1.5s timeout and automatic local rule fallback (NFR-01).
- GET  /api/v1/me/gap?vacancy={id} (UC-04 & FR-02: Quantitative Skill Gap Report)
- GET  /api/v1/me/recommendations/training (UC-05 & FR-03: Targeted Training Recommendations)
- GET  /api/v1/me/recommendations/jobs (UC-06 & FR-04: Calibrated Job Matches with Top-3 XAI explanation)
- POST /api/v1/me/recommendations/{id}/appeal (FR-11 & §5.6.4: Candidate Human Review Appeal)
- POST /api/v1/me/vacancies/{id}/interest (UC-06 & FR-07: Express interest & generate masked CandidateAlias)
"""
from decimal import Decimal
import secrets
from django.conf import settings
from django.core.cache import cache
from django.shortcuts import get_object_or_404
from django.utils import timezone
import httpx
from rest_framework import status
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from rest_framework.views import APIView

from accounts.authentication import record_audit_log
from assessments.models import JobSeeker_Skill
from jobs.models import CandidateAlias, JobVacancy
from matching.engine import (
    compute_skill_gap,
    match_candidate_to_vacancies,
    recommend_training_programs,
)
from matching.models import Match_Result
from training.models import TrainingProgram


_AI_HTTP_CLIENT = None


def _shared_client() -> httpx.Client:
    """Reuse one pooled keep-alive HTTP client for AI-service calls (no new TCP connection per call)."""
    global _AI_HTTP_CLIENT
    if _AI_HTTP_CLIENT is None:
        _AI_HTTP_CLIENT = httpx.Client(
            timeout=1.5,
            limits=httpx.Limits(max_connections=20, max_keepalive_connections=10),
        )
    return _AI_HTTP_CLIENT


class AIClient:
    """
    HTTP client to the Stateless FastAPI AI Service with strict 1.5s timeout (NFR-01 & Figure 5.8)
    and seamless deterministic fallback to the embedded engine if the external container is unreachable.
    """

    timeout_seconds = 1.5

    @classmethod
    def gap(cls, candidate_skills: dict, required_skills: list) -> dict:
        base_url = (getattr(settings, "AI_SERVICE_URL", "") or "").strip()
        if not base_url:
            return compute_skill_gap(candidate_skills, required_skills)
        url = f"{base_url}/v1/gap"
        try:
            client = _shared_client()
            resp = client.post(
                url,
                json={
                    "candidate_skills": candidate_skills,
                    "required_skills": required_skills,
                    "alert_threshold": float(getattr(settings, "GAP_ALERT_THRESHOLD", 0.25)),
                },
            )
            if resp.status_code == 200:
                return resp.json()
        except Exception:
            pass
        return compute_skill_gap(candidate_skills, required_skills)

    @classmethod
    def match(cls, sanitized_candidate: dict, vacancies: list) -> list:
        base_url = (getattr(settings, "AI_SERVICE_URL", "") or "").strip()
        if not base_url:
            return match_candidate_to_vacancies(sanitized_candidate, vacancies)
        url = f"{base_url}/v1/match"
        try:
            client = _shared_client()
            resp = client.post(
                url,
                json={"candidate": sanitized_candidate, "vacancies": vacancies},
            )
            if resp.status_code == 200:
                return resp.json().get("results", [])
        except Exception:
            pass
        return match_candidate_to_vacancies(sanitized_candidate, vacancies)

    @classmethod
    def recommend_training(cls, missing_skills: list, programs: list, region: str = "") -> list:
        base_url = (getattr(settings, "AI_SERVICE_URL", "") or "").strip()
        if not base_url:
            return recommend_training_programs(missing_skills, programs, region)
        url = f"{base_url}/v1/recommend/training"
        try:
            client = _shared_client()
            resp = client.post(
                url,
                json={
                    "missing_skills": missing_skills,
                    "programs": programs,
                    "candidate_region": region,
                },
            )
            if resp.status_code == 200:
                return resp.json().get("results", [])
        except Exception:
            pass
        return recommend_training_programs(missing_skills, programs, region)


def _build_candidate_skill_vector(js) -> dict:
    items = JobSeeker_Skill.objects.filter(jobseeker=js).select_related("skill")
    return {
        str(item.skill_id): {
            "level": item.level,
            "years": item.years,
            "source": item.source,
            "name_ar": item.skill.name_ar,
        }
        for item in items
    }


def _serialize_vacancy_requirements(vacancy: JobVacancy) -> list:
    if hasattr(vacancy, "_prefetched_objects_cache") and "required_skills" in vacancy._prefetched_objects_cache:
        reqs = vacancy.required_skills.all()
    else:
        reqs = vacancy.required_skills.select_related("skill").all()
    return [
        {
            "skill_id": str(r.skill_id),
            "skill_name_ar": r.skill.name_ar,
            "required_level": r.required_level,
            "weight": float(r.weight),
            "is_mandatory": r.is_mandatory,
        }
        for r in reqs
    ]


def ensure_candidate_alias(js, vacancy: JobVacancy, interest: bool = False) -> CandidateAlias:
    """Create or retrieve unique masked CandidateAlias (e.g., #A-1042) for (jobseeker, vacancy)."""
    alias_obj = CandidateAlias.objects.filter(jobseeker=js, vacancy=vacancy).first()
    if not alias_obj:
        code = f"#A-{secrets.randbelow(9000) + 1000}"
        while CandidateAlias.objects.filter(alias_code=code).exists():
            code = f"#A-{secrets.randbelow(9000) + 1000}"
        alias_obj = CandidateAlias.objects.create(
            alias_code=code,
            jobseeker=js,
            vacancy=vacancy,
            interest_expressed=interest,
            contact_status="none",
        )
    elif interest and not alias_obj.interest_expressed:
        alias_obj.interest_expressed = True
        alias_obj.save(update_fields=["interest_expressed"])
    return alias_obj


class MeSkillGapView(APIView):
    """
    UC-04 & FR-02: GET /api/v1/me/gap?vacancy={id}
    Computes weighted skill gap for the authenticated JobSeeker against a target vacancy
    (or the first open vacancy if none is specified).
    """

    permission_classes = [IsAuthenticated]

    def get(self, request):
        js = getattr(request.user, "jobseeker_profile", None)
        if not js:
            return Response(
                {"code": "FORBIDDEN", "message": "هذه الواجهة مخصصة للباحثين عن عمل فقط."},
                status=status.HTTP_403_FORBIDDEN,
            )

        vacancy_id = request.query_params.get("vacancy")
        spec_param = (request.query_params.get("specialization") or request.query_params.get("domain") or "").strip()
        target_spec = spec_param or getattr(js, "specialization", "") or ""
        extra_unknown = request.query_params.get("unknown_skill", "").strip()
        cache_key = f"nsp_me_gap_{request.user.id}_{vacancy_id or 'first'}_{target_spec}_{extra_unknown}"
        cached = cache.get(cache_key)
        if cached is not None:
            return Response(cached, status=status.HTTP_200_OK)

        vac_qs = (
            JobVacancy.objects.filter(status="open")
            .select_related("employer")
            .prefetch_related("required_skills__skill")
        )
        if vacancy_id:
            vacancy = get_object_or_404(vac_qs, id=vacancy_id)
        else:
            vacancy = (vac_qs.filter(specialization=target_spec).first() if target_spec else None) or vac_qs.first()
            if not vacancy:
                return Response(
                    {"code": "NOT_FOUND", "message": "لا توجد شواغر مفتوحة حالياً لحساب الفجوة."},
                    status=status.HTTP_404_NOT_FOUND,
                )

        cand_skills = _build_candidate_skill_vector(js)
        if extra_unknown:
            cand_skills[extra_unknown] = {"level": 2, "years": 0, "source": "self", "name_ar": extra_unknown}

        req_skills = _serialize_vacancy_requirements(vacancy)
        gap_report = AIClient.gap(cand_skills, req_skills)

        payload = {
            "vacancy_id": str(vacancy.id),
            "vacancy_title": vacancy.title,
            "vacancy_title_ar": vacancy.title,
            "vacancy_title_en": vacancy.title_en or vacancy.title,
            "specialization": vacancy.specialization,
            "employer_name": vacancy.employer.org_name,
            "region": vacancy.region,
            "sector": vacancy.sector,
            **gap_report,
        }
        cache.set(cache_key, payload, timeout=60)
        return Response(payload, status=status.HTTP_200_OK)


class MeTrainingRecommendationsView(APIView):
    """
    UC-05 & FR-03: GET /api/v1/me/recommendations/training?vacancy={id}
    Recommends active training programs ranked by their coverage of the JobSeeker's skill gaps.
    """

    permission_classes = [IsAuthenticated]

    def get(self, request):
        js = getattr(request.user, "jobseeker_profile", None)
        if not js:
            return Response(
                {"code": "FORBIDDEN", "message": "هذه الواجهة مخصصة للباحثين عن عمل فقط."},
                status=status.HTTP_403_FORBIDDEN,
            )

        vacancy_id = request.query_params.get("vacancy")
        target_spec = getattr(js, "specialization", "") or ""
        cache_key = f"nsp_me_train_recs_{request.user.id}_{vacancy_id or 'first'}_{target_spec}"
        cached = cache.get(cache_key)
        if cached is not None:
            return Response(cached, status=status.HTTP_200_OK)

        vac_qs = (
            JobVacancy.objects.filter(status="open")
            .select_related("employer")
            .prefetch_related("required_skills__skill")
        )
        vacancy = (
            get_object_or_404(vac_qs, id=vacancy_id)
            if vacancy_id
            else ((vac_qs.filter(specialization=target_spec).first() if target_spec else None) or vac_qs.first())
        )

        cand_skills = _build_candidate_skill_vector(js)
        if vacancy:
            req_skills = _serialize_vacancy_requirements(vacancy)
            gap_report = AIClient.gap(cand_skills, req_skills)
            missing_skills = gap_report["missing_skills"]
        else:
            missing_skills = []

        programs_qs = (
            TrainingProgram.objects.filter(is_active=True)
            .select_related("center")
            .prefetch_related("program_skills__skill")
        )
        serialized_programs = [
            {
                "program_id": str(p.id),
                "title": p.title,
                "center_name": p.center.name,
                "mode": p.mode,
                "duration_weeks": p.duration_weeks,
                "duration_hours": p.duration_hours,
                "region": p.region,
                "cost_band": p.cost_band,
                "skills": [
                    {
                        "skill_id": str(ps.skill_id),
                        "skill_name_ar": ps.skill.name_ar,
                        "level_gained": ps.level_gained,
                    }
                    for ps in p.program_skills.all()
                ],
            }
            for p in programs_qs
        ]

        recommendations = AIClient.recommend_training(
            missing_skills=missing_skills,
            programs=serialized_programs,
            region=request.user.region,
        )
        payload = {
            "target_vacancy_id": str(vacancy.id) if vacancy else None,
            "target_vacancy_title": vacancy.title if vacancy else None,
            "count": len(recommendations),
            "results": recommendations,
        }
        cache.set(cache_key, payload, timeout=60)
        return Response(payload, status=status.HTTP_200_OK)


class MeJobRecommendationsView(APIView):
    """
    UC-06 & FR-04: GET /api/v1/me/recommendations/jobs
    Matches the JobSeeker (with protected attributes stripped) against all open vacancies,
    persists `Match_Result` records and masked `CandidateAlias` codes, and returns calibrated
    confidence scores and Top-3 Arabic XAI explanations.
    """

    permission_classes = [IsAuthenticated]

    def get(self, request):
        js = getattr(request.user, "jobseeker_profile", None)
        if not js:
            return Response(
                {"code": "FORBIDDEN", "message": "هذه الواجهة مخصصة للباحثين عن عمل فقط."},
                status=status.HTTP_403_FORBIDDEN,
            )

        target_spec = getattr(js, "specialization", "") or ""
        cache_key = f"nsp_me_job_recs_{request.user.id}_{target_spec}"
        cached = cache.get(cache_key)
        if cached is not None:
            return Response(cached, status=status.HTTP_200_OK)

        # Strip protected attributes (full_name, gender, region, is_displaced, birth_year) per §4.7.3 Process 4.1
        sanitized_candidate = {
            "candidate_id": str(js.id),
            "years_experience": js.years_experience,
            "skills": _build_candidate_skill_vector(js),
        }

        vacancies_qs = (
            JobVacancy.objects.filter(status="open")
            .select_related("employer")
            .prefetch_related("required_skills__skill")
        )
        serialized_vacancies = [
            {
                "vacancy_id": str(v.id),
                "title": v.title,
                "employer_name": v.employer.org_name,
                "region": v.region,
                "sector": v.sector,
                "required_skills": _serialize_vacancy_requirements(v),
            }
            for v in vacancies_qs
        ]

        ai_matches = AIClient.match(sanitized_candidate, serialized_vacancies)
        vac_map = {str(v.id): v for v in vacancies_qs}
        alias_map = {
            a.vacancy_id: a for a in CandidateAlias.objects.filter(jobseeker=js)
        }

        enriched_results = []
        for m in ai_matches:
            vac = vac_map.get(m["vacancy_id"])
            if not vac:
                continue
            match_obj, _ = Match_Result.objects.update_or_create(
                jobseeker=js,
                vacancy=vac,
                model_version=m["model_version"],
                defaults={
                    "score": Decimal(str(m["score"])),
                    "confidence": Decimal(str(m["confidence"])),
                    "explanation": m["explanation"],
                },
            )
            alias_obj = alias_map.get(vac.id) or ensure_candidate_alias(js, vac)
            enriched_results.append(
                {
                    "recommendation_id": str(match_obj.id),
                    "vacancy_id": str(vac.id),
                    "vacancy_title": vac.title,
                    "vacancy_title_ar": vac.title,
                    "vacancy_title_en": vac.title_en or vac.title,
                    "specialization": vac.specialization,
                    "matches_specialization": bool(target_spec and vac.specialization == target_spec),
                    "employer_name": vac.employer.org_name,
                    "region": vac.region,
                    "sector": vac.sector,
                    "alias_code": alias_obj.alias_code,
                    "interest_expressed": alias_obj.interest_expressed,
                    "contact_status": alias_obj.contact_status,
                    "score": float(match_obj.score),
                    "confidence": float(match_obj.confidence),
                    "meets_confidence_threshold": match_obj.meets_threshold(),
                    "confidence_badge_ar": m["confidence_badge_ar"],
                    "overall_gap_pct": m["overall_gap_pct"],
                    "explanation": match_obj.explanation,
                    "appeal_status": match_obj.appeal_status,
                    "appeal_note": match_obj.appeal_note,
                }
            )

        if target_spec:
            enriched_results.sort(key=lambda item: (not item["matches_specialization"], -item["score"]))
        payload = {"results": enriched_results}
        cache.set(cache_key, payload, timeout=60)
        return Response(payload, status=status.HTTP_200_OK)


class AppealRecommendationView(APIView):
    """
    FR-11 & §5.6.4 State Machine (b): POST /api/v1/me/recommendations/{id}/appeal
    Transitions `Match_Result.appeal_status` from NULL -> `pending` for human review,
    enforcing Object-Level RBAC (candidate must own the recommendation).
    """

    permission_classes = [IsAuthenticated]

    def post(self, request, pk):
        js = getattr(request.user, "jobseeker_profile", None)
        match_obj = get_object_or_404(Match_Result, id=pk)
        if not js or match_obj.jobseeker_id != js.id:
            return Response(
                {
                    "code": "FORBIDDEN",
                    "message": "غير مصرح لك بالاعتراض على توصية لا تخصك (Object-Level RBAC).",
                },
                status=status.HTTP_403_FORBIDDEN,
            )

        if match_obj.appeal_status in ("upheld", "overturned"):
            return Response(
                {
                    "code": "CONFLICT",
                    "message": f"تم البت في هذا الاعتراض مسبقاً بالحالة النهائية ({match_obj.appeal_status}).",
                },
                status=status.HTTP_409_CONFLICT,
            )

        note = str(request.data.get("appeal_note", "أطلب مراجعة بشرية لنتيجة المطابقة.")).strip()
        match_obj.appeal_status = "pending"
        match_obj.appeal_note = note
        match_obj.appealed_at = timezone.now()
        match_obj.save(update_fields=["appeal_status", "appeal_note", "appealed_at"])
        cache.clear()

        record_audit_log(
            actor=request.user,
            action="RECOMMENDATION_APPEAL_SUBMITTED",
            target_type="Match_Result",
            target_id=str(match_obj.id),
            details={"vacancy_id": str(match_obj.vacancy_id), "appeal_status": "pending"},
            request=request,
        )
        return Response(
            {
                "recommendation_id": str(match_obj.id),
                "appeal_status": match_obj.appeal_status,
                "appealed_at": match_obj.appealed_at.isoformat(),
                "message": "تم تسجيل اعتراضك وإحالته إلى المراجعة البشرية بنجاح.",
            },
            status=status.HTTP_200_OK,
        )


class ExpressVacancyInterestView(APIView):
    """
    UC-06 & Table 5.13: POST /api/v1/me/vacancies/{id}/interest
    Allows a JobSeeker to express interest in a matched vacancy and generates their masked `CandidateAlias`.
    """

    permission_classes = [IsAuthenticated]

    def post(self, request, pk):
        js = getattr(request.user, "jobseeker_profile", None)
        if not js:
            return Response(
                {"code": "FORBIDDEN", "message": "يتطلب ملف باحث عن عمل لإبداء الاهتمام بالوظيفة."},
                status=status.HTTP_403_FORBIDDEN,
            )

        vacancy = get_object_or_404(JobVacancy, id=pk, status="open")
        alias_obj = ensure_candidate_alias(js, vacancy, interest=True)
        cache.clear()

        record_audit_log(
            actor=request.user,
            action="VACANCY_INTEREST_EXPRESSED",
            target_type="CandidateAlias",
            target_id=str(alias_obj.id),
            details={"vacancy_id": str(vacancy.id), "alias_code": alias_obj.alias_code},
            request=request,
        )
        return Response(
            {
                "vacancy_id": str(vacancy.id),
                "alias_code": alias_obj.alias_code,
                "interest_expressed": alias_obj.interest_expressed,
                "contact_status": alias_obj.contact_status,
                "message": f"تم إبداء اهتمامك بالوظيفة بمعرّفك المقنّع ({alias_obj.alias_code}) دون كشف هويتك الشخصية.",
            },
            status=status.HTTP_200_OK,
        )
