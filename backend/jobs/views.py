"""
Views and State Machine for `jobs` App (§5.3.3, §5.5.3 UC-10, §5.6.4 State Machine (a), §5.8.4, §5.9.1 Table 5.13):
- GET, POST /api/v1/vacancies (UC-09: Post vacancy with required skills & weights summing to 1.0)
- GET  /api/v1/vacancies/{id}/candidates (UC-10: Masked candidate list via CandidateAlias; reveals PII only if contact_status == 'accepted')
- POST /api/v1/vacancies/{id}/contact-requests (UC-10: Employer requests identity reveal: none -> requested)
- GET  /api/v1/me/contact-requests (JobSeeker views pending/decided identity reveal requests)
- PATCH /api/v1/me/contact-requests/{id} (UC-10: JobSeeker accepts or rejects reveal: requested -> accepted | rejected)
"""
from decimal import Decimal
from django.core.cache import cache
from django.db.models import Prefetch
from django.shortcuts import get_object_or_404
from django.utils import timezone
from rest_framework import status
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from rest_framework.views import APIView

from accounts.authentication import RolePermission, record_audit_log
from accounts.models import Consent, JobSeeker
from assessments.models import JobSeeker_Skill, Skill
from jobs.models import CandidateAlias, JobVacancy, JobVacancy_Skill
from matching.models import Match_Result
from matching.views import (
    AIClient,
    _build_candidate_skill_vector,
    _serialize_vacancy_requirements,
    ensure_candidate_alias,
)
from sync.models import Notification


class VacancyListCreateView(APIView):
    """
    UC-09 & FR-04 / FR-07: GET, POST /api/v1/vacancies
    - GET: List open vacancies with required skills and weights.
    - POST: Approved Employer posts a new vacancy and its required skills (sum of weights == 1.0).
    """

    permission_classes = [IsAuthenticated]

    def get(self, request):
        region = request.query_params.get("region", "")
        sector = request.query_params.get("sector", "")
        spec = (request.query_params.get("specialization") or request.query_params.get("domain") or "").strip()
        all_flag = request.query_params.get("all", "0").strip().lower() in ("1", "true", "yes")
        # Only the owning employer (for their own vacancies) or admin can query non-open (draft/closed) vacancies
        if request.user.role in ("employer", "admin"):
            vac_status = request.query_params.get("status", "open")
        else:
            vac_status = "open"
        js = getattr(request.user, "jobseeker_profile", None)
        user_spec = js.specialization if js else ""
        role_scope = f"employer_{request.user.id}" if request.user.role == "employer" else f"role_{request.user.role}_{user_spec}"
        cache_key = f"nsp_vacancies_list_{role_scope}_{vac_status}_{region}_{sector}_{spec}_{all_flag}"
        cached = cache.get(cache_key)
        if cached is not None:
            return Response(cached, status=status.HTTP_200_OK)

        qs = (
            JobVacancy.objects.select_related("employer")
            .prefetch_related("required_skills__skill")
            .order_by("-published_at")
        )
        # Multi-tenant competitive privacy: an employer only views their own company's vacancies
        if request.user.role == "employer":
            qs = qs.filter(employer__user=request.user)
        if vac_status != "all":
            qs = qs.filter(status=vac_status)
        if region:
            qs = qs.filter(region=region)
        if sector:
            qs = qs.filter(sector=sector)
        if spec and spec != "all":
            qs = qs.filter(specialization=spec)

        results = [
            {
                "id": str(v.id),
                "employer_id": str(v.employer_id),
                "employer_name": v.employer.org_name,
                "title": v.title,
                "title_ar": v.title,
                "title_en": v.title_en or v.title,
                "description": v.description,
                "description_ar": v.description,
                "description_en": v.description_en or v.description,
                "region": v.region,
                "sector": v.sector,
                "specialization": v.specialization,
                "domain": v.specialization,
                "matches_specialization": bool(user_spec and v.specialization == user_spec),
                "status": v.status,
                "published_at": v.published_at.isoformat(),
                "required_skills": [
                    {
                        "skill_id": str(r.skill_id),
                        "skill_name_ar": r.skill.name_ar,
                        "skill_name_en": r.skill.name_en,
                        "required_level": r.required_level,
                        "weight": float(r.weight),
                        "is_mandatory": r.is_mandatory,
                    }
                    for r in v.required_skills.all()
                ],
            }
            for v in qs
        ]
        if user_spec and not spec and not all_flag:
            results.sort(key=lambda item: not item["matches_specialization"])
        payload = {"results": results}
        cache.set(cache_key, payload, timeout=60)
        return Response(payload, status=status.HTTP_200_OK)

    def post(self, request):
        if request.user.role not in ("employer", "admin"):
            return Response(
                {"code": "FORBIDDEN", "message": "نشر الوظائف متاح لأصحاب العمل المعتمدين فقط."},
                status=status.HTTP_403_FORBIDDEN,
            )

        emp = getattr(request.user, "employer_profile", None)
        if request.user.role == "employer" and (not emp or not emp.is_approved):
            return Response(
                {
                    "code": "FORBIDDEN",
                    "message": "لا يُسمح بنشر الشواغر قبل اعتماد حساب الشركة من إدارة النظام (§5.8.2).",
                },
                status=status.HTTP_403_FORBIDDEN,
            )

        data = request.data
        if request.user.role == "employer" and data.get("employer_id") and str(data.get("employer_id")) != str(emp.id):
            return Response(
                {
                    "code": "FORBIDDEN",
                    "message": "غير مصرح بنشر وظيفة باسم شركة أخرى (Multi-Tenant Isolation).",
                },
                status=status.HTTP_403_FORBIDDEN,
            )
        req_skills_input = data.get("required_skills", [])
        if not req_skills_input:
            return Response(
                {
                    "code": "VALIDATION_ERROR",
                    "message": "يجب تحديد مهارة مطلوبة واحدة على الأقل مع وزنها النسبي.",
                },
                status=status.HTTP_400_BAD_REQUEST,
            )

        # Enforce programmatic constraint: sum of weights == 1.0 (§5.8.4 Table 5.11)
        total_weight = sum(Decimal(str(item.get("weight", 0))) for item in req_skills_input)
        if abs(total_weight - Decimal("1.00")) > Decimal("0.01"):
            return Response(
                {
                    "code": "VALIDATION_ERROR",
                    "message": f"مجموع الأوزان النسبية للمهارات يجب أن يساوي 1.00 (المجموع الحالي: {total_weight}).",
                },
                status=status.HTTP_400_BAD_REQUEST,
            )

        vacancy = JobVacancy.objects.create(
            employer=emp,
            title=data["title"],
            title_en=data.get("title_en", ""),
            description=data.get("description", ""),
            description_en=data.get("description_en", ""),
            region=data.get("region", emp.region if emp else "الخرطوم"),
            sector=data.get("sector", emp.sector if emp else "عام"),
            specialization=data.get("specialization", ""),
            status=data.get("status", "open"),
        )

        for item in req_skills_input:
            skill = get_object_or_404(Skill, id=item["skill_id"])
            JobVacancy_Skill.objects.create(
                vacancy=vacancy,
                skill=skill,
                required_level=int(item.get("required_level", 3)),
                weight=Decimal(str(item["weight"])),
                is_mandatory=bool(item.get("is_mandatory", False)),
            )

        record_audit_log(
            actor=request.user,
            action="VACANCY_PUBLISHED",
            target_type="JobVacancy",
            target_id=str(vacancy.id),
            details={"title": vacancy.title, "skills_count": len(req_skills_input)},
            request=request,
        )
        cache.clear()
        return Response(
            {
                "id": str(vacancy.id),
                "title": vacancy.title,
                "status": vacancy.status,
                "required_skills": _serialize_vacancy_requirements(vacancy),
            },
            status=status.HTTP_201_CREATED,
        )


class VacancyDetailView(APIView):
    """
    DELETE /api/v1/vacancies/{id} & /api/v1/jobs/{id}
    Allows the owning approved Employer or Admin to delete a vacancy cleanly.
    """

    permission_classes = [IsAuthenticated]

    def delete(self, request, pk):
        vacancy = get_object_or_404(JobVacancy.objects.select_related("employer"), id=pk)
        emp = getattr(request.user, "employer_profile", None)
        if request.user.role != "admin" and (not emp or vacancy.employer_id != emp.id):
            return Response(
                {
                    "code": "FORBIDDEN",
                    "message": "غير مصرح لك بحذف وظيفة لا تتبع لمنشأتك (Object-Level RBAC).",
                },
                status=status.HTTP_403_FORBIDDEN,
            )
        vac_id = str(vacancy.id)
        vac_title = vacancy.title
        vacancy.delete()
        cache.clear()
        record_audit_log(
            actor=request.user,
            action="VACANCY_DELETED",
            target_type="JobVacancy",
            target_id=vac_id,
            details={"title": vac_title},
            request=request,
        )
        return Response({"status": "deleted", "id": vac_id}, status=status.HTTP_200_OK)


def _compute_all_matches_for_vacancy(vacancy: JobVacancy):
    """
    Ensure all JobSeekers with active `matching` consent are evaluated for this vacancy.
    Optimized with `select_related` and `Prefetch` to prevent N+1 queries.
    """
    consented_user_ids = Consent.objects.filter(
        purpose="matching", revoked_at__isnull=True
    ).values_list("user_id", flat=True)
    jobseekers = list(
        JobSeeker.objects.filter(
            user_id__in=consented_user_ids, user__is_active=True
        )
        .select_related("user")
        .prefetch_related(
            Prefetch("skills", queryset=JobSeeker_Skill.objects.select_related("skill"))
        )
    )

    serialized_vac = [
        {
            "vacancy_id": str(vacancy.id),
            "title": vacancy.title,
            "region": vacancy.region,
            "sector": vacancy.sector,
            "required_skills": _serialize_vacancy_requirements(vacancy),
        }
    ]
    for js in jobseekers:
        cand_skills = {
            str(item.skill_id): {
                "level": item.level,
                "years": item.years,
                "source": item.source,
                "name_ar": item.skill.name_ar,
            }
            for item in js.skills.all()
        }
        sanitized_cand = {
            "candidate_id": str(js.id),
            "years_experience": js.years_experience,
            "skills": cand_skills,
        }
        matches = AIClient.match(sanitized_cand, serialized_vac)
        if matches:
            m = matches[0]
            Match_Result.objects.update_or_create(
                jobseeker=js,
                vacancy=vacancy,
                model_version=m["model_version"],
                defaults={
                    "score": Decimal(str(m["score"])),
                    "confidence": Decimal(str(m["confidence"])),
                    "explanation": m["explanation"],
                },
            )
            ensure_candidate_alias(js, vacancy)


class VacancyMaskedCandidatesView(APIView):
    """
    UC-10 & FR-07 / FR-11: GET /api/v1/vacancies/{id}/candidates
    Returns candidates ranked descending by match score using masked `CandidateAlias` (#A-XXXX).
    - Strictly enforces Object-Level RBAC: Only the Employer who owns the vacancy (or Admin) can access.
    - Strictly hides PII (full_name, phone, email, gender, displacement, birth_year) unless `contact_status == 'accepted'`.
    - Optimized with `select_related` and `Prefetch` to eliminate N+1 database queries.
    """

    permission_classes = [IsAuthenticated]

    def get(self, request, pk):
        vacancy = get_object_or_404(
            JobVacancy.objects.select_related("employer").prefetch_related("required_skills__skill"),
            id=pk,
        )
        if request.user.role != "admin":
            emp = getattr(request.user, "employer_profile", None)
            if not emp or vacancy.employer_id != emp.id:
                return Response(
                    {
                        "code": "FORBIDDEN",
                        "message": "غير مصرح لك باستعراض مرشحي وظيفة لا تتبع لمنشأتك (Object-Level RBAC).",
                    },
                    status=status.HTTP_403_FORBIDDEN,
                )

        _compute_all_matches_for_vacancy(vacancy)

        min_exp = int(request.query_params.get("min_experience", 0))
        verif_source = request.query_params.get("verification_source")

        active_consent_uids = set(
            Consent.objects.filter(purpose="matching", revoked_at__isnull=True).values_list("user_id", flat=True)
        )
        revoked_only_uids = (
            set(Consent.objects.filter(purpose="matching", revoked_at__isnull=False).values_list("user_id", flat=True))
            - active_consent_uids
        )

        matches_qs = list(
            Match_Result.objects.filter(vacancy=vacancy, jobseeker__user__is_active=True)
            .exclude(jobseeker__user_id__in=revoked_only_uids)
            .select_related("jobseeker", "jobseeker__user")
            .prefetch_related(
                Prefetch("jobseeker__skills", queryset=JobSeeker_Skill.objects.select_related("skill"))
            )
            .order_by("-score", "-confidence")
        )
        alias_map = {
            a.jobseeker_id: a for a in CandidateAlias.objects.filter(vacancy=vacancy)
        }

        candidates_list = []
        for mr in matches_qs:
            js = mr.jobseeker
            if js.years_experience < min_exp:
                continue

            js_skills = list(js.skills.all())
            if verif_source and not any(s.source == verif_source for s in js_skills):
                continue

            alias_obj = alias_map.get(js.id) or ensure_candidate_alias(js, vacancy)
            is_revealed = alias_obj.contact_status == "accepted"

            candidate_entry = {
                "alias_id": str(alias_obj.id),
                "alias_code": alias_obj.alias_code,
                "recommendation_id": str(mr.id),
                "score": float(mr.score),
                "confidence": float(mr.confidence),
                "meets_confidence_threshold": mr.meets_threshold(),
                "years_experience": js.years_experience,
                "education_level": js.education_level,
                "verified_skills": [
                    {
                        "skill_name_ar": s.skill.name_ar,
                        "level": s.level,
                        "source": s.source,
                        "verification_status": s.verification_status,
                    }
                    for s in js_skills
                ],
                "explanation": mr.explanation,
                "contact_status": alias_obj.contact_status,
                "interest_expressed": alias_obj.interest_expressed,
                "requested_at": alias_obj.requested_at.isoformat() if alias_obj.requested_at else None,
                "revealed_at": alias_obj.revealed_at.isoformat() if alias_obj.revealed_at else None,
                # Identity & Contact details disclosed ONLY when candidate explicitly accepts (UC-10 Step 6)
                "revealed_identity": (
                    {
                        "full_name": js.full_name,
                        "phone": js.user.phone,
                        "email": js.user.email,
                        "region": js.user.region,
                    }
                    if is_revealed
                    else None
                ),
            }
            candidates_list.append(candidate_entry)

        return Response(
            {
                "vacancy_id": str(vacancy.id),
                "vacancy_title": vacancy.title,
                "blind_screening_enforced": True,
                "count": len(candidates_list),
                "candidates": candidates_list,
            },
            status=status.HTTP_200_OK,
        )


class EmployerContactRequestView(APIView):
    """
    UC-10 Step 4 & §5.6.4 State Machine (a): POST /api/v1/vacancies/{id}/contact-requests
    Employer requests identity reveal for a masked candidate (`alias_code` or `alias_id`):
    - Guard: Must be the Employer who published the vacancy.
    - Transition: `none` -> `requested`
    - Action: Record `requested_at`, notify candidate, and append to `Audit_Log`.
    """

    permission_classes = [IsAuthenticated]

    def post(self, request, pk):
        vacancy = get_object_or_404(JobVacancy.objects.select_related("employer"), id=pk)
        emp = getattr(request.user, "employer_profile", None)
        if request.user.role != "admin" and (not emp or vacancy.employer_id != emp.id):
            return Response(
                {
                    "code": "FORBIDDEN",
                    "message": "غير مصرح لك بطلب كشف هوية لمرشح في وظيفة لا تملكها (Object-Level RBAC).",
                },
                status=status.HTTP_403_FORBIDDEN,
            )

        alias_code = request.data.get("alias_code")
        alias_id = request.data.get("alias_id")
        if alias_id:
            alias_obj = get_object_or_404(CandidateAlias, id=alias_id, vacancy=vacancy)
        else:
            alias_obj = get_object_or_404(CandidateAlias, alias_code=alias_code, vacancy=vacancy)

        if alias_obj.contact_status in ("accepted", "rejected"):
            return Response(
                {
                    "code": "CONFLICT",
                    "message": f"طلب التواصل في حالة نهائية مسبقاً ({alias_obj.contact_status}).",
                },
                status=status.HTTP_409_CONFLICT,
            )

        alias_obj.contact_status = "requested"
        alias_obj.requested_at = timezone.now()
        alias_obj.save(update_fields=["contact_status", "requested_at"])

        Notification.objects.create(
            user=alias_obj.jobseeker.user,
            channel="inapp",
            template="contact_request",
            payload={
                "alias_id": str(alias_obj.id),
                "alias_code": alias_obj.alias_code,
                "vacancy_title": vacancy.title,
                "employer_name": vacancy.employer.org_name,
            },
            status="sent",
        )

        record_audit_log(
            actor=request.user,
            action="CONTACT_REVEAL_REQUESTED",
            target_type="CandidateAlias",
            target_id=str(alias_obj.id),
            details={
                "alias_code": alias_obj.alias_code,
                "vacancy_id": str(vacancy.id),
                "contact_status": "requested",
            },
            request=request,
        )
        return Response(
            {
                "alias_id": str(alias_obj.id),
                "alias_code": alias_obj.alias_code,
                "contact_status": alias_obj.contact_status,
                "requested_at": alias_obj.requested_at.isoformat(),
                "message": "تم إرسال طلب كشف الهوية والتواصل إلى المرشح وبانتظار موافقته الصريحة.",
            },
            status=status.HTTP_200_OK,
        )


class MeContactRequestListView(APIView):
    """GET /api/v1/me/contact-requests — JobSeeker lists identity reveal requests."""

    permission_classes = [IsAuthenticated]

    def get(self, request):
        js = getattr(request.user, "jobseeker_profile", None)
        if not js or request.user.role != "jobseeker":
            return Response(
                {"code": "FORBIDDEN", "message": "هذه الواجهة مخصصة للباحثين عن عمل فقط."},
                status=status.HTTP_403_FORBIDDEN,
            )

        qs = (
            CandidateAlias.objects.filter(jobseeker=js)
            .exclude(contact_status="none")
            .select_related("vacancy", "vacancy__employer")
            .order_by("-requested_at")
        )
        results = [
            {
                "id": str(a.id),
                "alias_code": a.alias_code,
                "vacancy_id": str(a.vacancy_id),
                "vacancy_title": a.vacancy.title,
                "employer_name": a.vacancy.employer.org_name,
                "contact_status": a.contact_status,
                "requested_at": a.requested_at.isoformat() if a.requested_at else None,
                "decided_at": a.decided_at.isoformat() if a.decided_at else None,
                "revealed_at": a.revealed_at.isoformat() if a.revealed_at else None,
            }
            for a in qs
        ]
        return Response({"results": results}, status=status.HTTP_200_OK)


class CandidateContactDecisionView(APIView):
    """
    UC-10 Step 5-6 & §5.6.4 State Machine (a): PATCH /api/v1/me/contact-requests/{id}
    JobSeeker approves or rejects identity reveal:
    - Guard: Only the target JobSeeker (`alias.jobseeker.user == request.user`), and current status must be `requested`.
    - Transition: `requested` -> `accepted` | `rejected`
    - Action: Set `decided_at` (and `revealed_at` if accepted) and log in `Audit_Log`.
    """

    permission_classes = [IsAuthenticated]

    def patch(self, request, pk):
        js = getattr(request.user, "jobseeker_profile", None)
        alias_obj = get_object_or_404(CandidateAlias, id=pk)
        if not js or alias_obj.jobseeker_id != js.id:
            return Response(
                {
                    "code": "FORBIDDEN",
                    "message": "غير مصرح لك بالبت في طلب كشف هوية لا يخصك (Object-Level RBAC).",
                },
                status=status.HTTP_403_FORBIDDEN,
            )

        if alias_obj.contact_status != "requested":
            return Response(
                {
                    "code": "CONFLICT",
                    "message": f"لا يمكن تغيير حالة الطلب من الحالة الحالية ({alias_obj.contact_status}).",
                },
                status=status.HTTP_409_CONFLICT,
            )

        decision = request.data.get("decision") or request.data.get("contact_status")
        if decision not in ("accepted", "rejected"):
            return Response(
                {
                    "code": "VALIDATION_ERROR",
                    "message": "القرار يجب أن يكون accepted (موافقة) أو rejected (رفض).",
                },
                status=status.HTTP_400_BAD_REQUEST,
            )

        now = timezone.now()
        alias_obj.contact_status = decision
        alias_obj.decided_at = now
        if decision == "accepted":
            alias_obj.revealed_at = now
        alias_obj.save(update_fields=["contact_status", "decided_at", "revealed_at"])

        record_audit_log(
            actor=request.user,
            action=f"CONTACT_REVEAL_{decision.upper()}",
            target_type="CandidateAlias",
            target_id=str(alias_obj.id),
            details={"alias_code": alias_obj.alias_code, "decision": decision},
            request=request,
        )
        return Response(
            {
                "id": str(alias_obj.id),
                "alias_code": alias_obj.alias_code,
                "contact_status": alias_obj.contact_status,
                "decided_at": alias_obj.decided_at.isoformat(),
                "revealed_at": alias_obj.revealed_at.isoformat() if alias_obj.revealed_at else None,
                "message": (
                    "تمت الموافقة على كشف بيانات التواصل لصاحب العمل."
                    if decision == "accepted"
                    else "تم رفض الطلب ولن تُكشف أي بيانات شخصية لصاحب العمل."
                ),
            },
            status=status.HTTP_200_OK,
        )
