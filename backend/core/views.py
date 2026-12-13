"""
Core API Views for National Skills Intelligence Platform (NSIS):
- GET /api/v1/catalog/ — Sudanese Universities & 10 Specializations with domain skills
- GET /api/v1/search/?q=<query>&lang=<ar|en> — Bilingual search across jobs, skills, courses, specializations, universities
"""
from django.core.cache import cache
from django.db.models import Q
from rest_framework import status
from rest_framework.permissions import AllowAny
from rest_framework.response import Response
from rest_framework.views import APIView

from assessments.models import Skill
from core.catalog import SPECIALIZATIONS, SUDAN_UNIVERSITIES
from jobs.models import JobVacancy
from training.models import TrainingProgram


class CatalogView(APIView):
    """
    GET /api/v1/catalog/
    Returns Sudanese universities and all 10 specializations with their skills.
    """

    permission_classes = [AllowAny]

    def get(self, request):
        cache_key = "nsp_catalog_v1"
        cached = cache.get(cache_key)
        if cached is not None:
            return Response(cached, status=status.HTTP_200_OK)

        db_skills = list(Skill.objects.all())
        by_code = {s.code: s for s in db_skills if s.code}
        by_name_ar = {s.name_ar: s for s in db_skills}

        enriched_specs = []
        for spec in SPECIALIZATIONS:
            skills_out = []
            for sk in spec["skills"]:
                db_sk = by_code.get(sk["code"]) or by_name_ar.get(sk["name_ar"])
                skills_out.append(
                    {
                        "id": str(db_sk.id) if db_sk else None,
                        "code": sk["code"],
                        "name_ar": sk["name_ar"],
                        "name_en": sk["name_en"],
                        "category": sk["category"],
                        "is_informal": sk["is_informal"],
                    }
                )
            enriched_specs.append(
                {
                    "code": spec["code"],
                    "name_ar": spec["name_ar"],
                    "name_en": spec["name_en"],
                    "sector_ar": spec["sector_ar"],
                    "sector_en": spec["sector_en"],
                    "skills": skills_out,
                }
            )

        payload = {
            "universities": SUDAN_UNIVERSITIES,
            "specializations": enriched_specs,
        }
        cache.set(cache_key, payload, timeout=120)
        return Response(payload, status=status.HTTP_200_OK)


class GlobalSearchView(APIView):
    """
    GET /api/v1/search/?q=<query>&lang=<ar|en>
    Searches across jobs, skills, courses, specializations, and universities.
    """

    permission_classes = [AllowAny]

    def get(self, request):
        q = request.query_params.get("q", "").strip()
        lang = request.query_params.get("lang", "ar").strip().lower()
        if lang not in ("ar", "en"):
            lang = "ar"

        if not q:
            return Response(
                {
                    "query": "",
                    "lang": lang,
                    "jobs": [],
                    "skills": [],
                    "courses": [],
                    "specializations": [],
                    "universities": [],
                },
                status=status.HTTP_200_OK,
            )

        q_lower = q.lower()
        js = getattr(request.user, "jobseeker_profile", None) if getattr(request.user, "is_authenticated", False) else None
        user_spec = getattr(js, "specialization", "") if js else ""

        # 1. Specializations
        matched_specs = [
            {
                "code": s["code"],
                "name_ar": s["name_ar"],
                "name_en": s["name_en"],
                "sector_ar": s["sector_ar"],
                "sector_en": s["sector_en"],
            }
            for s in SPECIALIZATIONS
            if (
                q_lower in s["code"].lower()
                or q_lower in s["name_ar"].lower()
                or q_lower in s["name_en"].lower()
                or q_lower in s["sector_ar"].lower()
                or q_lower in s["sector_en"].lower()
            )
        ]

        # 2. Universities
        matched_unis = [
            u
            for u in SUDAN_UNIVERSITIES
            if (
                q_lower in u["id"].lower()
                or q_lower in u["name_ar"].lower()
                or q_lower in u["name_en"].lower()
                or q_lower in u["state"].lower()
                or q_lower in u["state_en"].lower()
            )
        ]

        # 3. Skills
        skill_qs = Skill.objects.filter(
            Q(name_ar__icontains=q)
            | Q(name_en__icontains=q)
            | Q(category__icontains=q)
            | Q(description__icontains=q)
            | Q(code__icontains=q)
            | Q(specialization__icontains=q)
        ).order_by("name_ar")[:25]
        matched_skills = [
            {
                "id": str(sk.id),
                "code": sk.code,
                "name_ar": sk.name_ar,
                "name_en": sk.name_en,
                "category": sk.category,
                "specialization": sk.specialization,
                "is_informal": sk.is_informal,
            }
            for sk in skill_qs
        ]
        if user_spec:
            matched_skills.sort(key=lambda item: item["specialization"] != user_spec)

        # 4. Open Jobs
        job_qs = (
            JobVacancy.objects.filter(status="open")
            .filter(
                Q(title__icontains=q)
                | Q(title_en__icontains=q)
                | Q(description__icontains=q)
                | Q(description_en__icontains=q)
                | Q(sector__icontains=q)
                | Q(region__icontains=q)
                | Q(specialization__icontains=q)
            )
            .select_related("employer")
            .order_by("-published_at")[:25]
        )
        matched_jobs = [
            {
                "id": str(v.id),
                "title": v.title,
                "title_ar": v.title,
                "title_en": v.title_en or v.title,
                "employer_name": v.employer.org_name,
                "region": v.region,
                "sector": v.sector,
                "specialization": v.specialization,
            }
            for v in job_qs
        ]
        if user_spec:
            matched_jobs.sort(key=lambda item: item["specialization"] != user_spec)

        # 5. Active Training Courses
        course_qs = (
            TrainingProgram.objects.filter(is_active=True)
            .filter(
                Q(title__icontains=q)
                | Q(title_en__icontains=q)
                | Q(region__icontains=q)
                | Q(specialization__icontains=q)
                | Q(center__name__icontains=q)
            )
            .select_related("center")[:25]
        )
        matched_courses = [
            {
                "id": str(c.id),
                "title": c.title,
                "title_ar": c.title,
                "title_en": c.title_en or c.title,
                "center_name": c.center.name,
                "mode": c.mode,
                "region": c.region,
                "specialization": c.specialization,
            }
            for c in course_qs
        ]
        if user_spec:
            matched_courses.sort(key=lambda item: item["specialization"] != user_spec)

        return Response(
            {
                "query": q,
                "lang": lang,
                "jobs": matched_jobs,
                "skills": matched_skills,
                "courses": matched_courses,
                "specializations": matched_specs,
                "universities": matched_unis,
            },
            status=status.HTTP_200_OK,
        )
