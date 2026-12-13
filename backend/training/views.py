"""
Views and Certificate Services for `training` App (§5.3.3, §5.7.1 CertificateService, §5.9.1 Table 5.13):
- GET, POST /api/v1/programs (UC-12: Publish and manage training programs & target skills)
- POST /api/v1/certificates (UC-13 & FR-05: Issue digital skill certificate with 12-char unique QR code)
- GET  /api/v1/certificates/verify/{code} (UC-11 & FR-05: Public instant verification of QR certificate code)
- GET  /api/v1/me/cv (UC-07 & FR-05: Generate digital Skill Card & QR CV for the JobSeeker)
"""
import secrets
import string
from django.core.cache import cache
from django.shortcuts import get_object_or_404
from rest_framework import status
from rest_framework.permissions import AllowAny, IsAuthenticated
from rest_framework.response import Response
from rest_framework.views import APIView

from accounts.authentication import record_audit_log
from accounts.models import JobSeeker
from core.ratelimit import check_rate_limit, rate_limit_response
from assessments.models import JobSeeker_Assessment, JobSeeker_Skill, Skill
from matching.models import Match_Result
from training.models import Certificate, TrainingProgram, TrainingProgram_Skill


def generate_certificate_code() -> str:
    """
    Generate an unguessable 12-character alphanumeric verification code (FR-05: 12 chars).
    Formatted as `SDN-XXXX-XXXX` (12 alphanumeric characters excluding hyphens, or 12 chars compact).
    """
    alphabet = string.ascii_uppercase + string.digits
    while True:
        code = "".join(secrets.choice(alphabet) for _ in range(12))
        if not Certificate.objects.filter(code=code).exists():
            return code


class TrainingProgramListCreateView(APIView):
    """
    UC-12 & FR-03: GET, POST /api/v1/programs
    - GET: List active training programs and the skills they provide.
    - POST: Approved TrainingCenter publishes a new training program and links its skills.
    """

    permission_classes = [IsAuthenticated]

    def get(self, request):
        spec = (request.query_params.get("specialization") or request.query_params.get("domain") or "").strip()
        all_flag = request.query_params.get("all", "0").strip().lower() in ("1", "true", "yes")
        js = getattr(request.user, "jobseeker_profile", None)
        user_spec = js.specialization if js else ""
        role_scope = f"trainer_{request.user.id}" if request.user.role == "trainer" else f"role_{request.user.role}_{user_spec}"
        cache_key = f"nsp_programs_list_{role_scope}_{spec}_{all_flag}"
        cached = cache.get(cache_key)
        if cached is not None:
            return Response(cached, status=status.HTTP_200_OK)

        qs = (
            TrainingProgram.objects.filter(is_active=True)
            .select_related("center")
            .prefetch_related("program_skills__skill")
        )
        # Multi-tenant competitive privacy: a training center only views its own published programs
        if request.user.role == "trainer":
            qs = qs.filter(center__user=request.user)
        if spec and spec != "all":
            qs = qs.filter(specialization=spec)
        results = [
            {
                "id": str(p.id),
                "center_id": str(p.center_id),
                "center_name": p.center.name,
                "accreditation_no": p.center.accreditation_no,
                "title": p.title,
                "title_ar": p.title,
                "title_en": p.title_en or p.title,
                "specialization": p.specialization,
                "domain": p.specialization,
                "matches_specialization": bool(user_spec and p.specialization == user_spec),
                "duration_weeks": p.duration_weeks,
                "duration_hours": p.duration_hours,
                "mode": p.mode,
                "region": p.region,
                "cost_band": p.cost_band,
                "skills": [
                    {
                        "skill_id": str(ps.skill_id),
                        "skill_name_ar": ps.skill.name_ar,
                        "skill_name_en": ps.skill.name_en,
                        "level_gained": ps.level_gained,
                    }
                    for ps in p.program_skills.all()
                ],
            }
            for p in qs
        ]
        if user_spec and not spec and not all_flag:
            results.sort(key=lambda item: not item["matches_specialization"])
        payload = {"results": results}
        cache.set(cache_key, payload, timeout=60)
        return Response(payload, status=status.HTTP_200_OK)

    def post(self, request):
        if request.user.role not in ("trainer", "admin"):
            return Response(
                {"code": "FORBIDDEN", "message": "نشر البرامج التدريبية متاح لمراكز التدريب المعتمدة فقط."},
                status=status.HTTP_403_FORBIDDEN,
            )

        tc = getattr(request.user, "training_center_profile", None)
        if request.user.role == "trainer" and (not tc or not tc.is_approved):
            return Response(
                {"code": "FORBIDDEN", "message": "يجب اعتماد مركز التدريب من الإدارة قبل نشر البرامج."},
                status=status.HTTP_403_FORBIDDEN,
            )

        data = request.data
        if request.user.role == "trainer" and data.get("center_id") and str(data.get("center_id")) != str(tc.id):
            return Response(
                {"code": "FORBIDDEN", "message": "غير مصرح بنشر برنامج تدريبي باسم مركز آخر (Multi-Tenant Isolation)."},
                status=status.HTTP_403_FORBIDDEN,
            )
        program = TrainingProgram.objects.create(
            center=tc,
            title=data["title"],
            title_en=data.get("title_en", ""),
            specialization=data.get("specialization", ""),
            duration_weeks=int(data.get("duration_weeks", 2)),
            duration_hours=int(data.get("duration_hours", 12)),
            mode=data.get("mode", "onsite"),
            region=data.get("region", tc.region if tc else "الخرطوم"),
            cost_band=data.get("cost_band", "مجاني مدعوم"),
            is_active=True,
        )

        for item in data.get("skills", []):
            skill = get_object_or_404(Skill, id=item["skill_id"])
            TrainingProgram_Skill.objects.create(
                program=program,
                skill=skill,
                level_gained=min(5, max(1, int(item.get("level_gained", 3)))),
            )

        record_audit_log(
            actor=request.user,
            action="TRAINING_PROGRAM_PUBLISHED",
            target_type="TrainingProgram",
            target_id=str(program.id),
            details={"title": program.title},
            request=request,
        )
        cache.clear()
        return Response(
            {"id": str(program.id), "title": program.title, "mode": program.mode},
            status=status.HTTP_201_CREATED,
        )


class TrainingProgramDetailView(APIView):
    """
    DELETE /api/v1/programs/{id} & /api/v1/training/courses/{id}
    Allows the owning TrainingCenter or Admin to delete/deactivate a training program cleanly.
    """

    permission_classes = [IsAuthenticated]

    def delete(self, request, pk):
        program = get_object_or_404(TrainingProgram.objects.select_related("center"), id=pk)
        tc = getattr(request.user, "training_center_profile", None)
        if request.user.role != "admin" and (not tc or program.center_id != tc.id):
            return Response(
                {
                    "code": "FORBIDDEN",
                    "message": "غير مصرح لك بحذف برنامج تدريبي لا يتبع لمركزك (Object-Level RBAC).",
                },
                status=status.HTTP_403_FORBIDDEN,
            )
        prog_id = str(program.id)
        prog_title = program.title
        program.delete()
        cache.clear()
        record_audit_log(
            actor=request.user,
            action="TRAINING_PROGRAM_DELETED",
            target_type="TrainingProgram",
            target_id=prog_id,
            details={"title": prog_title},
            request=request,
        )
        return Response({"status": "deleted", "id": prog_id}, status=status.HTTP_200_OK)


class IssueCertificateView(APIView):
    """
    UC-13 & FR-05: GET, POST /api/v1/certificates
    - GET: Strictly isolated by tenant/role:
        * Trainer sees ONLY certificates issued by their own TrainingCenter (`issuer=tc`).
        * JobSeeker sees ONLY their own personal certificates (`jobseeker=js`).
        * Admin sees all certificates.
        * Other roles (Employer, Analyst, Attestor) are forbidden (403) and must use `/api/v1/certificates/verify/{code}`.
    - POST: Approved TrainingCenter (or Admin) issues a digital skill certificate with a unique
      12-character verification code and updates `JobSeeker_Skill` status to `certified`.
    """

    permission_classes = [IsAuthenticated]

    def get(self, request):
        if request.user.role == "trainer":
            tc = getattr(request.user, "training_center_profile", None)
            if not tc:
                return Response({"results": []}, status=status.HTTP_200_OK)
            qs = Certificate.objects.filter(issuer=tc).select_related("jobseeker", "skill", "issuer").order_by("-issued_at")
        elif request.user.role == "jobseeker":
            js = getattr(request.user, "jobseeker_profile", None)
            if not js:
                return Response({"results": []}, status=status.HTTP_200_OK)
            qs = Certificate.objects.filter(jobseeker=js).select_related("jobseeker", "skill", "issuer").order_by("-issued_at")
        elif request.user.role == "admin":
            qs = Certificate.objects.select_related("jobseeker", "skill", "issuer").order_by("-issued_at")
        else:
            return Response(
                {
                    "code": "FORBIDDEN",
                    "message": "غير مصرح لك باستعراض سجل الشهادات؛ يرجى استخدام بوابة التحقق الفوري برمز الشهادة (Multi-Tenant Isolation).",
                },
                status=status.HTTP_403_FORBIDDEN,
            )
        return Response(
            {
                "results": [
                    {
                        "id": str(c.id),
                        "code": c.code,
                        "jobseeker_id": str(c.jobseeker_id),
                        "holder_name": c.jobseeker.full_name,
                        "skill_name_ar": c.skill.name_ar,
                        "level": c.level,
                        "issuer_name": c.issuer.name if c.issuer else "منصة ذكاء المهارات الوطنية",
                        "issued_at": c.issued_at.isoformat(),
                        "is_valid": c.is_valid,
                    }
                    for c in qs
                ]
            },
            status=status.HTTP_200_OK,
        )

    def post(self, request):
        if request.user.role not in ("trainer", "admin"):
            return Response(
                {"code": "FORBIDDEN", "message": "إصدار الشهادات متاح لمراكز التدريب المعتمدة فقط (§5.8.2)."},
                status=status.HTTP_403_FORBIDDEN,
            )

        tc = getattr(request.user, "training_center_profile", None)
        if request.user.role == "trainer" and (not tc or not tc.is_approved):
            return Response(
                {"code": "FORBIDDEN", "message": "مركز التدريب غير معتمد بعد لإصدار الشهادات."},
                status=status.HTTP_403_FORBIDDEN,
            )
        spoofed_issuer = request.data.get("issuer_id") or request.data.get("center_id")
        if request.user.role == "trainer" and spoofed_issuer and str(spoofed_issuer) != str(tc.id):
            return Response(
                {"code": "FORBIDDEN", "message": "غير مصرح بإصدار شهادة باسم مركز تدريب آخر (Multi-Tenant Isolation)."},
                status=status.HTTP_403_FORBIDDEN,
            )

        js = get_object_or_404(JobSeeker, id=request.data.get("jobseeker_id"))
        skill = get_object_or_404(Skill, id=request.data.get("skill_id"))
        level = min(5, max(1, int(request.data.get("level", 4))))

        cert = Certificate.objects.create(
            jobseeker=js,
            skill=skill,
            issuer=tc,
            level=level,
            code=generate_certificate_code(),
        )

        JobSeeker_Skill.objects.update_or_create(
            jobseeker=js,
            skill=skill,
            defaults={
                "level": level,
                "source": "certified",
                "verification_status": "certified",
            },
        )

        record_audit_log(
            actor=request.user,
            action="CERTIFICATE_ISSUED",
            target_type="Certificate",
            target_id=str(cert.id),
            details={"code": cert.code, "skill": skill.name_ar, "level": level},
            request=request,
        )
        cache.clear()
        return Response(
            {
                "id": str(cert.id),
                "code": cert.code,
                "qr_payload": cert.qr_payload(),
                "jobseeker_id": str(js.id),
                "skill_name_ar": skill.name_ar,
                "level": cert.level,
                "issuer_name": tc.name if tc else "منصة ذكاء المهارات الوطنية",
                "issued_at": cert.issued_at.isoformat(),
                "is_valid": cert.is_valid,
            },
            status=status.HTTP_201_CREATED,
        )


class VerifyCertificatePublicView(APIView):
    """
    UC-11 & FR-05 / Table 5.13: GET /api/v1/certificates/verify/{code}
    Public instant verification page for employers and institutions scanning a QR code or entering `code`.
    """

    permission_classes = [AllowAny]

    def get(self, request, code: str):
        allowed, retry_after = check_rate_limit(request, "cert_verify_public", limit=60, window_seconds=60)
        if not allowed:
            return rate_limit_response(retry_after)
        norm_code = code.strip().upper()
        cache_key = f"nsp_cert_verify_{norm_code}"
        cached = cache.get(cache_key)
        if cached is not None:
            return Response(cached[0], status=cached[1])

        cert = (
            Certificate.objects.filter(code=norm_code)
            .select_related("jobseeker", "skill", "issuer")
            .first()
        )
        if not cert:
            not_found_payload = {
                "valid": False,
                "status": "not_found",
                "code": code,
                "message": "كود الشهادة غير موجود في السجل الوطني للمهارات.",
            }
            cache.set(cache_key, (not_found_payload, status.HTTP_404_NOT_FOUND), timeout=60)
            return Response(not_found_payload, status=status.HTTP_404_NOT_FOUND)

        found_payload = {
            "valid": cert.is_valid,
            "status": "valid" if cert.is_valid else "revoked",
            "code": cert.code,
            "qr_payload": cert.qr_payload(),
            "holder_name": cert.jobseeker.full_name,
            "skill_name_ar": cert.skill.name_ar,
            "skill_category": cert.skill.category,
            "is_informal_skill": cert.skill.is_informal,
            "level": cert.level,
            "issuer_name": cert.issuer.name if cert.issuer else "منصة ذكاء المهارات الوطنية",
            "issuer_accreditation_no": cert.issuer.accreditation_no if cert.issuer else "NAT-GOV-SD",
            "issued_at": cert.issued_at.isoformat(),
            "revoked_at": cert.revoked_at.isoformat() if cert.revoked_at else None,
            "legal_notice_ar": (
                "هذه الشهادة إثبات كفاءة ومهارة عملية مبنية على التقييم الموضوعي، "
                "ولا تُعادل الدرجات الأكاديمية الجامعية (§5.16)."
            ),
        }
        cache.set(cache_key, (found_payload, status.HTTP_200_OK), timeout=60)
        return Response(found_payload, status=status.HTTP_200_OK)


class MeDigitalCVView(APIView):
    """
    UC-07 & FR-05 / Table 5.13: GET /api/v1/me/cv
    Generates the JobSeeker's verified Digital Skill Card & QR CV.
    Automatically issues a micro-credential badge if the JobSeeker passed a practical assessment
    or achieved calibrated match confidence >= 0.85 (Figure 5.5 & §5.10.1).
    """

    permission_classes = [IsAuthenticated]

    def get(self, request):
        js = getattr(request.user, "jobseeker_profile", None)
        if not js:
            return Response(
                {"code": "FORBIDDEN", "message": "هذه الواجهة مخصصة للباحثين عن عمل فقط."},
                status=status.HTTP_403_FORBIDDEN,
            )

        skills_qs = JobSeeker_Skill.objects.filter(jobseeker=js).select_related("skill").order_by("-level")
        certs_qs = Certificate.objects.filter(jobseeker=js).select_related("skill", "issuer").order_by("-issued_at")

        # Auto-issue digital skill badge if the candidate has an assessed/attested skill without a certificate yet
        if not certs_qs.exists():
            verified_skill = skills_qs.filter(source__in=["assessed", "attested", "certified"]).first()
            if verified_skill:
                Certificate.objects.create(
                    jobseeker=js,
                    skill=verified_skill.skill,
                    issuer=None,
                    level=verified_skill.level,
                    code=generate_certificate_code(),
                )
                certs_qs = Certificate.objects.filter(jobseeker=js).select_related("skill", "issuer").order_by("-issued_at")

        high_conf_matches = Match_Result.objects.filter(
            jobseeker=js, confidence__gte=0.85
        ).count()
        completed_assessments = JobSeeker_Assessment.objects.filter(
            jobseeker=js, status="graded"
        ).count()

        primary_cert = certs_qs.first()
        return Response(
            {
                "jobseeker_id": str(js.id),
                "full_name": js.full_name,
                "phone": request.user.phone,
                "region": request.user.region,
                "education_level": js.education_level,
                "years_experience": js.years_experience,
                "is_identity_verified": request.user.is_verified,
                "verification_method": request.user.verification_method,
                "qualified_for_qr_cv": bool(primary_cert or high_conf_matches > 0),
                "qr_verification_code": primary_cert.code if primary_cert else None,
                "qr_verification_url": primary_cert.qr_payload() if primary_cert else None,
                "completed_assessments_count": completed_assessments,
                "high_confidence_matches_count": high_conf_matches,
                "skills": [
                    {
                        "skill_name_ar": s.skill.name_ar,
                        "category": s.skill.category,
                        "is_informal": s.skill.is_informal,
                        "level": s.level,
                        "years": s.years,
                        "source": s.source,
                        "verification_status": s.verification_status,
                    }
                    for s in skills_qs
                ],
                "certificates": [
                    {
                        "id": str(c.id),
                        "code": c.code,
                        "skill_name_ar": c.skill.name_ar,
                        "level": c.level,
                        "issuer_name": c.issuer.name if c.issuer else "منصة ذكاء المهارات الوطنية",
                        "issued_at": c.issued_at.isoformat(),
                        "is_valid": c.is_valid,
                        "qr_payload": c.qr_payload(),
                    }
                    for c in certs_qs
                ],
            },
            status=status.HTTP_200_OK,
        )
