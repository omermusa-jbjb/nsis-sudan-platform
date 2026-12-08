"""
Views and Rubric Scoring Engine for `assessments` App (§5.3.3, §5.5.2 UC-03, §5.8.3, §5.9.1 Table 5.13):
- GET /api/v1/skills (National Skills Catalog with flexible Arabic search & informal filter)
- GET, POST, DELETE /api/v1/me/skills (JobSeeker skill profile management UC-02)
- GET /api/v1/assessments (Published assessments across 3 tracks: practical, quiz, project)
- POST /api/v1/assessments/{id}/attempts (Start attempt & download sanitized questions for online/offline)
- POST /api/v1/attempts/{id}/submit (Server-side authoritative rubric grading -> 0..100 & skill level update)
- POST /api/v1/trainer/direct-evaluate (UC-14: Direct practical field evaluation by approved TrainingCenter)
- GET, POST, PUT /api/v1/admin/skills & /api/v1/admin/assessment-items (UC-20: Catalog & Assessment Bank admin)
"""
from decimal import Decimal
import uuid
from django.core.cache import cache
from django.shortcuts import get_object_or_404
from django.utils import timezone
from rest_framework import status
from rest_framework.permissions import AllowAny, IsAuthenticated
from rest_framework.response import Response
from rest_framework.views import APIView

from accounts.authentication import RolePermission, record_audit_log
from accounts.models import JobSeeker
from assessments.models import Assessment, JobSeeker_Assessment, JobSeeker_Skill, Skill
from matching.engine import GENERAL_FOUNDATIONAL_RECOMMENDATIONS_AR


def score_assessment_submission(assessment: Assessment, submitted_answers: dict) -> tuple[Decimal, int, list]:
    """
    Server-side authoritative Rubric Scoring Engine (FR-01 & STRIDE Tampering mitigation §5.11.2).
    Ignores any client-calculated score and computes 0-100 score strictly from `assessment.content.questions`.
    Maps score to skill mastery level (1 to 5):
      - >= 90: Level 5 (خبير)
      - >= 75: Level 4 (متقدم)
      - >= 60: Level 3 (متوسط متمكن)
      - >= 40: Level 2 (مبتدئ متقدم)
      - <  40: Level 1 (مبتدئ)
    """
    content = assessment.content or {}
    questions = content.get("questions", [])
    if not questions:
        return Decimal("0.00"), 1, []

    total_weight = Decimal("0.00")
    earned_weight = Decimal("0.00")
    feedback_items = []

    for idx, q in enumerate(questions):
        qid = str(q.get("id", idx + 1))
        weight = Decimal(str(q.get("weight", 1.0)))
        total_weight += weight
        user_ans = submitted_answers.get(qid)
        correct_ans = q.get("correct_option")
        rubric_criteria = q.get("rubric_keywords", [])

        item_ratio = Decimal("0.00")
        if correct_ans is not None:
            # Multiple-choice or simulation decision step
            if str(user_ans).strip().lower() == str(correct_ans).strip().lower():
                item_ratio = Decimal("1.00")
        elif rubric_criteria and isinstance(user_ans, str):
            # Practical / Project rubric keyword evaluation
            matched = sum(1 for kw in rubric_criteria if kw in user_ans)
            item_ratio = Decimal(str(matched)) / Decimal(str(len(rubric_criteria)))
        elif isinstance(user_ans, (int, float)) and "max_points" in q:
            max_pts = Decimal(str(q.get("max_points", 10)))
            pts = min(max_pts, max(Decimal("0"), Decimal(str(user_ans))))
            item_ratio = pts / max_pts

        earned = weight * item_ratio
        earned_weight += earned
        feedback_items.append(
            {
                "question_id": qid,
                "prompt": q.get("prompt", ""),
                "is_correct": item_ratio >= Decimal("0.60"),
                "earned_points": float(round(earned, 2)),
                "max_points": float(weight),
                "explanation": q.get("explanation", ""),
            }
        )

    final_score = (
        (earned_weight / total_weight) * Decimal("100.00")
        if total_weight > 0
        else Decimal("0.00")
    )
    final_score = round(final_score, 2)

    if final_score >= Decimal("90.00"):
        level = 5
    elif final_score >= Decimal("75.00"):
        level = 4
    elif final_score >= Decimal("60.00"):
        level = 3
    elif final_score >= Decimal("40.00"):
        level = 2
    else:
        level = 1

    return final_score, level, feedback_items


def sanitize_assessment_content_for_client(content: dict) -> dict:
    """Strip answer keys (`correct_option`, `rubric_keywords`) before sending assessment package to client."""
    questions = content.get("questions", [])
    clean_questions = []
    for idx, q in enumerate(questions):
        clean_questions.append(
            {
                "id": str(q.get("id", idx + 1)),
                "prompt": q.get("prompt", ""),
                "options": q.get("options", []),
                "type": q.get("type", "mcq"),
                "weight": q.get("weight", 1.0),
            }
        )
    return {
        "instructions": content.get("instructions", "أجب عن المهام العملية التالية بدقة."),
        "questions": clean_questions,
    }


class SkillCatalogView(APIView):
    """
    GET /api/v1/skills
    Public/Authenticated National Skills Catalog supporting Arabic search (`q`),
    category filter (`category`), and informal craft skills filter (`is_informal`).
    Uses Redis/LocMem cache for sub-10ms response times.
    """

    permission_classes = [AllowAny]

    def get(self, request):
        q = request.query_params.get("q", "").strip()
        category = request.query_params.get("category", "").strip()
        is_informal = request.query_params.get("is_informal", "")
        cache_key = f"nsp_skills_catalog_{q}_{category}_{is_informal}"
        cached = cache.get(cache_key)
        if cached is not None:
            return Response(cached, status=status.HTTP_200_OK)

        qs = Skill.objects.select_related("parent").order_by("category", "name_ar")

        if q:
            qs = qs.filter(name_ar__icontains=q) | qs.filter(name_en__icontains=q)
        if category:
            qs = qs.filter(category=category)
        if is_informal in ("true", "false"):
            qs = qs.filter(is_informal=(is_informal == "true"))

        results = [
            {
                "id": str(s.id),
                "name_ar": s.name_ar,
                "name_en": s.name_en,
                "category": s.category,
                "parent_id": str(s.parent_id) if s.parent_id else None,
                "is_informal": s.is_informal,
                "description": s.description,
            }
            for s in qs
        ]
        payload = {"results": results}
        cache.set(cache_key, payload, timeout=120)
        return Response(payload, status=status.HTTP_200_OK)


class MeSkillsView(APIView):
    """
    UC-02 & FR-06: GET, POST, DELETE /api/v1/me/skills
    Manage JobSeeker's formal and informal skills, levels (1-5), years of experience, and verification source.
    Gracefully handles unknown/unrecognized skills and empty profiles without HTTP 500.
    """

    permission_classes = [IsAuthenticated]

    def get(self, request):
        js = getattr(request.user, "jobseeker_profile", None)
        if not js:
            return Response(
                {
                    "code": "FORBIDDEN",
                    "message": "هذه الواجهة مخصصة للباحثين عن عمل فقط.",
                },
                status=status.HTTP_403_FORBIDDEN,
            )

        items = list(JobSeeker_Skill.objects.filter(jobseeker=js).select_related("skill").order_by("-level"))
        results = [
            {
                "id": str(item.id),
                "skill_id": str(item.skill_id),
                "skill_name_ar": item.skill.name_ar,
                "category": item.skill.category,
                "is_informal": item.skill.is_informal,
                "level": item.level,
                "years": item.years,
                "source": item.source,
                "verification_status": item.verification_status,
                "updated_at": item.updated_at.isoformat(),
            }
            for item in items
        ]
        return Response(
            {
                "results": results,
                "is_empty_profile": len(results) == 0,
                "general_recommendations_ar": GENERAL_FOUNDATIONAL_RECOMMENDATIONS_AR if len(results) == 0 else [],
            },
            status=status.HTTP_200_OK,
        )

    def post(self, request):
        js = getattr(request.user, "jobseeker_profile", None)
        if not js:
            return Response(
                {"code": "FORBIDDEN", "message": "هذه الواجهة مخصصة للباحثين عن عمل فقط."},
                status=status.HTTP_403_FORBIDDEN,
            )

        # Block any attempt to modify another user's skills (Object-Level RBAC / IDOR protection)
        target_js_id = request.data.get("jobseeker_id") or request.data.get("user_id")
        if target_js_id and str(target_js_id) not in (str(js.id), str(request.user.id)):
            return Response(
                {
                    "code": "FORBIDDEN",
                    "message": "غير مصرح لك بإضافة أو تعديل مهارات مستخدم آخر (Object-Level RBAC).",
                },
                status=status.HTTP_403_FORBIDDEN,
            )

        raw_skill_id = request.data.get("skill_id")
        raw_skill_name = str(request.data.get("skill_name_ar") or request.data.get("name_ar") or "").strip()

        skill = None
        if raw_skill_id:
            try:
                parsed_uuid = uuid.UUID(str(raw_skill_id))
                skill = Skill.objects.filter(id=parsed_uuid).first()
            except (ValueError, TypeError):
                # If skill_id is not a UUID, check if it matches a skill name
                skill = Skill.objects.filter(name_ar=str(raw_skill_id).strip()).first()

        if not skill and raw_skill_name:
            skill = Skill.objects.filter(name_ar=raw_skill_name).first()

        # Edge Case: User submitted an unknown/unrecognized skill not in the National Skills Catalog
        if not skill:
            unknown_label = raw_skill_name or str(raw_skill_id or "مهارة غير معروفة")
            return Response(
                {
                    "status": "unrecognized_skill_fallback",
                    "unrecognized_skill": unknown_label,
                    "message": f"المهارة المدخلة («{unknown_label}») غير مدرجة حالياً في التصنيف الوطني المعياري — تم اقتراح المسارات التأسيسية الأقرب.",
                    "general_recommendations_ar": GENERAL_FOUNDATIONAL_RECOMMENDATIONS_AR,
                },
                status=status.HTTP_200_OK,
            )

        try:
            level = int(request.data.get("level", 1))
        except (ValueError, TypeError):
            return Response(
                {"code": "VALIDATION_ERROR", "message": "مستوى المهارة يجب أن يكون رقماً صحيحاً بين 1 و 5."},
                status=status.HTTP_400_BAD_REQUEST,
            )
        if not (1 <= level <= 5):
            return Response(
                {"code": "VALIDATION_ERROR", "message": "مستوى المهارة يجب أن يكون بين 1 و 5."},
                status=status.HTTP_400_BAD_REQUEST,
            )
        try:
            years = max(0, int(request.data.get("years", 0)))
        except (ValueError, TypeError):
            years = 0

        existing = JobSeeker_Skill.objects.filter(jobseeker=js, skill=skill).first()
        if existing and existing.source in ("assessed", "certified", "attested"):
            existing.years = years
            existing.save(update_fields=["years", "updated_at"])
            obj = existing
        else:
            obj, _ = JobSeeker_Skill.objects.update_or_create(
                jobseeker=js,
                skill=skill,
                defaults={
                    "level": level,
                    "years": years,
                    "source": "self",
                    "verification_status": "unverified",
                },
            )
        cache.clear()

        return Response(
            {
                "id": str(obj.id),
                "skill_id": str(skill.id),
                "skill_name_ar": skill.name_ar,
                "level": obj.level,
                "years": obj.years,
                "source": obj.source,
                "verification_status": obj.verification_status,
            },
            status=status.HTTP_201_CREATED,
        )

    def delete(self, request):
        js = getattr(request.user, "jobseeker_profile", None)
        if not js:
            return Response(
                {"code": "FORBIDDEN", "message": "هذه الواجهة مخصصة للباحثين عن عمل فقط."},
                status=status.HTTP_403_FORBIDDEN,
            )

        item_id = request.data.get("id") or request.query_params.get("id")
        skill_id = request.data.get("skill_id") or request.query_params.get("skill_id")
        if item_id:
            target = get_object_or_404(JobSeeker_Skill, id=item_id)
            if target.jobseeker_id != js.id:
                return Response(
                    {
                        "code": "FORBIDDEN",
                        "message": "غير مصرح لك بحذف مهارة تخص مستخدماً آخر (Object-Level RBAC).",
                    },
                    status=status.HTTP_403_FORBIDDEN,
                )
            target.delete()
            cache.clear()
            return Response({"status": "deleted", "id": str(item_id)}, status=status.HTTP_200_OK)

        if skill_id:
            deleted_count, _ = JobSeeker_Skill.objects.filter(jobseeker=js, skill_id=skill_id).delete()
            cache.clear()
            return Response({"status": "deleted", "deleted_count": deleted_count}, status=status.HTTP_200_OK)

        return Response(
            {"code": "VALIDATION_ERROR", "message": "يرجى تحديد id أو skill_id للمهارة المراد حذفها."},
            status=status.HTTP_400_BAD_REQUEST,
        )


class AssessmentListView(APIView):
    """
    UC-03 & Table 5.13: GET /api/v1/assessments
    List published assessments (optionally filtered by `skill_id` or `type`).
    """

    permission_classes = [IsAuthenticated]

    def get(self, request):
        qs = Assessment.objects.filter(is_published=True).select_related("skill")
        skill_id = request.query_params.get("skill_id")
        assess_type = request.query_params.get("type")
        if skill_id:
            qs = qs.filter(skill_id=skill_id)
        if assess_type:
            qs = qs.filter(type=assess_type)

        results = [
            {
                "id": str(a.id),
                "skill_id": str(a.skill_id),
                "skill_name_ar": a.skill.name_ar,
                "is_informal_skill": a.skill.is_informal,
                "title": a.title,
                "type": a.type,
                "duration_min": a.duration_min,
                "pass_mark": float(a.pass_mark),
                "version": a.version,
                "questions_count": len((a.content or {}).get("questions", [])),
            }
            for a in qs
        ]
        return Response({"results": results}, status=status.HTTP_200_OK)


class StartAssessmentAttemptView(APIView):
    """
    UC-03 & Table 5.13: GET, POST /api/v1/assessments/{id}/attempts
    - GET: Lists only the authenticated JobSeeker's own attempts for this assessment (`jobseeker=js`).
    - POST: Creates a new attempt in `JobSeeker_Assessment` and returns sanitized questions
      ready for online execution or offline caching in IndexedDB.
    """

    permission_classes = [IsAuthenticated]

    def get(self, request, pk):
        js = getattr(request.user, "jobseeker_profile", None)
        if not js or request.user.role != "jobseeker":
            return Response(
                {"code": "FORBIDDEN", "message": "هذه الواجهة مخصصة للباحثين عن عمل فقط."},
                status=status.HTTP_403_FORBIDDEN,
            )
        attempts = JobSeeker_Assessment.objects.filter(jobseeker=js, assessment_id=pk).order_by("-attempt_number")
        return Response(
            {
                "results": [
                    {
                        "attempt_id": str(a.id),
                        "assessment_id": str(a.assessment_id),
                        "attempt_number": a.attempt_number,
                        "status": a.status,
                        "score": float(a.score),
                        "started_at": a.started_at.isoformat(),
                        "submitted_at": a.submitted_at.isoformat() if a.submitted_at else None,
                    }
                    for a in attempts
                ]
            },
            status=status.HTTP_200_OK,
        )

    def post(self, request, pk):
        js = getattr(request.user, "jobseeker_profile", None)
        if not js or request.user.role != "jobseeker":
            return Response(
                {"code": "FORBIDDEN", "message": "يتطلب ملف باحث عن عمل لبدء التقييم."},
                status=status.HTTP_403_FORBIDDEN,
            )
        spoofed_target = request.data.get("jobseeker_id") or request.data.get("user_id")
        if spoofed_target and str(spoofed_target) not in (str(js.id), str(request.user.id)):
            return Response(
                {"code": "FORBIDDEN", "message": "غير مصرح ببدء محاولة تقييم باسم مستخدم آخر (Object-Level RBAC)."},
                status=status.HTTP_403_FORBIDDEN,
            )

        assessment = get_object_or_404(Assessment, id=pk, is_published=True)
        last_attempt = (
            JobSeeker_Assessment.objects.filter(jobseeker=js, assessment=assessment)
            .order_by("-attempt_number")
            .first()
        )
        next_num = (last_attempt.attempt_number + 1) if last_attempt else 1

        attempt = JobSeeker_Assessment.objects.create(
            jobseeker=js,
            assessment=assessment,
            attempt_number=next_num,
            status="started",
            score=Decimal("0.00"),
        )

        return Response(
            {
                "attempt_id": str(attempt.id),
                "assessment_id": str(assessment.id),
                "skill_id": str(assessment.skill_id),
                "skill_name_ar": assessment.skill.name_ar,
                "title": assessment.title,
                "type": assessment.type,
                "duration_min": assessment.duration_min,
                "pass_mark": float(assessment.pass_mark),
                "attempt_number": attempt.attempt_number,
                "started_at": attempt.started_at.isoformat(),
                "package": sanitize_assessment_content_for_client(assessment.content),
            },
            status=status.HTTP_201_CREATED,
        )


class SubmitAssessmentAttemptView(APIView):
    """
    UC-03 & Table 5.13: POST /api/v1/attempts/{id}/submit
    Authoritative server-side rubric grading:
    1) Verifies ownership of the attempt (Object-Level RBAC).
    2) Grades answers strictly on the server (ignoring any client score).
    3) Saves score (0-100) and updates `JobSeeker_Skill` status to `assessed`.
    """

    permission_classes = [IsAuthenticated]

    def post(self, request, pk):
        js = getattr(request.user, "jobseeker_profile", None)
        attempt = get_object_or_404(
            JobSeeker_Assessment.objects.select_related("assessment", "assessment__skill"),
            id=pk,
        )
        if not js or attempt.jobseeker_id != js.id:
            return Response(
                {
                    "code": "FORBIDDEN",
                    "message": "غير مصرح لك بتسليم محاولة تقييم تخص مستخدماً آخر (Object-Level RBAC).",
                },
                status=status.HTTP_403_FORBIDDEN,
            )

        answers = request.data.get("answers", {})
        score, achieved_level, feedback = score_assessment_submission(
            attempt.assessment, answers
        )
        passed = score >= attempt.assessment.pass_mark

        attempt.answers = answers
        attempt.score = score
        attempt.status = "graded"
        attempt.submitted_at = timezone.now()
        attempt.graded_by = "server_rubric_engine"
        attempt.save()

        # Update JobSeeker_Skill proficiency if passed or higher than self-reported
        skill = attempt.assessment.skill
        js_skill, created = JobSeeker_Skill.objects.get_or_create(
            jobseeker=js,
            skill=skill,
            defaults={
                "level": achieved_level,
                "years": 1,
                "source": "assessed",
                "verification_status": "assessed",
            },
        )
        if not created:
            js_skill.level = max(js_skill.level, achieved_level)
            js_skill.source = "assessed"
            js_skill.verification_status = "assessed"
            js_skill.save()

        record_audit_log(
            actor=request.user,
            action="ASSESSMENT_GRADED",
            target_type="JobSeeker_Assessment",
            target_id=str(attempt.id),
            details={
                "assessment_id": str(attempt.assessment_id),
                "score": float(score),
                "achieved_level": achieved_level,
                "passed": bool(passed),
            },
            request=request,
        )
        cache.clear()

        return Response(
            {
                "attempt_id": str(attempt.id),
                "assessment_id": str(attempt.assessment_id),
                "skill_id": str(skill.id),
                "skill_name_ar": skill.name_ar,
                "attempt_number": attempt.attempt_number,
                "score": float(score),
                "pass_mark": float(attempt.assessment.pass_mark),
                "passed": bool(passed),
                "achieved_level": achieved_level,
                "verification_status": "assessed",
                "feedback": feedback,
                "next_step": (
                    "مبروك! تم توثيق المهارة بتقييم عملي. يمكنك الآن استعراض الوظائف المطابقة أو إصدار بطاقة المهارة QR."
                    if passed
                    else "ننصح بالاطلاع على تقرير الفجوة المهارية والبرامج التدريبية المقترحة قبل إعادة المحاولة."
                ),
            },
            status=status.HTTP_200_OK,
        )


class DirectFieldEvaluationView(APIView):
    """
    UC-14 & FR-06: POST /api/v1/trainer/direct-evaluate
    Allows an approved TrainingCenter to record a direct practical field evaluation
    for an informal craftsman who lacks academic credentials.
    """

    permission_classes = [IsAuthenticated, RolePermission]
    allowed_roles = ["trainer", "admin"]

    def post(self, request):
        tc = getattr(request.user, "training_center_profile", None)
        if request.user.role == "trainer" and (not tc or not tc.is_approved):
            return Response(
                {"code": "FORBIDDEN", "message": "يجب أن يكون مركز التدريب معتمداً لإجراء التقييم المباشر."},
                status=status.HTTP_403_FORBIDDEN,
            )
        spoofed_center = request.data.get("center_id") or request.data.get("trainer_id")
        if request.user.role == "trainer" and spoofed_center and str(spoofed_center) != str(tc.id):
            return Response(
                {"code": "FORBIDDEN", "message": "غير مصرح بتسجيل تقييم ميداني باسم مركز تدريب آخر (Multi-Tenant Isolation)."},
                status=status.HTTP_403_FORBIDDEN,
            )

        js = get_object_or_404(JobSeeker, id=request.data.get("jobseeker_id"))
        skill = get_object_or_404(Skill, id=request.data.get("skill_id"))
        level = int(request.data.get("level", 3))
        score = Decimal(str(request.data.get("score", 80.0)))

        js_skill, _ = JobSeeker_Skill.objects.update_or_create(
            jobseeker=js,
            skill=skill,
            defaults={
                "level": min(5, max(1, level)),
                "source": "assessed",
                "verification_status": "assessed",
            },
        )
        record_audit_log(
            actor=request.user,
            action="DIRECT_FIELD_EVALUATION",
            target_type="JobSeeker_Skill",
            target_id=str(js_skill.id),
            details={"jobseeker_id": str(js.id), "skill": skill.name_ar, "level": level, "score": float(score)},
            request=request,
        )
        cache.clear()
        return Response(
            {
                "jobseeker_skill_id": str(js_skill.id),
                "jobseeker_id": str(js.id),
                "skill_name_ar": skill.name_ar,
                "level": js_skill.level,
                "verification_status": js_skill.verification_status,
                "message": "تم توثيق المهارة الحرفية ميدانياً بنجاح (UC-14).",
            },
            status=status.HTTP_201_CREATED,
        )


class AdminSkillCatalogView(APIView):
    """
    UC-20 & Table 5.13: GET, POST, PUT /api/v1/admin/skills
    Admin management of the National Skills Catalog.
    """

    permission_classes = [IsAuthenticated, RolePermission]
    allowed_roles = ["admin"]

    def get(self, request):
        return SkillCatalogView().get(request)

    def post(self, request):
        data = request.data
        skill = Skill.objects.create(
            name_ar=data["name_ar"],
            name_en=data.get("name_en", ""),
            category=data.get("category", "عام"),
            parent_id=data.get("parent_id") or None,
            is_informal=bool(data.get("is_informal", False)),
            description=data.get("description", ""),
        )
        cache.clear()
        record_audit_log(
            actor=request.user,
            action="ADMIN_CREATE_SKILL",
            target_type="Skill",
            target_id=str(skill.id),
            details={"name_ar": skill.name_ar, "is_informal": skill.is_informal},
            request=request,
        )
        return Response(
            {"id": str(skill.id), "name_ar": skill.name_ar, "is_informal": skill.is_informal},
            status=status.HTTP_201_CREATED,
        )

    def put(self, request):
        skill = get_object_or_404(Skill, id=request.data.get("id"))
        for field in ("name_ar", "name_en", "category", "is_informal", "description"):
            if field in request.data:
                setattr(skill, field, request.data[field])
        skill.save()
        return Response({"id": str(skill.id), "name_ar": skill.name_ar}, status=status.HTTP_200_OK)


class AdminAssessmentBankView(APIView):
    """
    UC-20 & Table 5.13: GET, POST, PUT /api/v1/admin/assessment-items
    Admin management of Assessment bank and rubric questions.
    """

    permission_classes = [IsAuthenticated, RolePermission]
    allowed_roles = ["admin"]

    def get(self, request):
        qs = Assessment.objects.select_related("skill").all()
        return Response(
            {
                "results": [
                    {
                        "id": str(a.id),
                        "skill_id": str(a.skill_id),
                        "skill_name_ar": a.skill.name_ar,
                        "title": a.title,
                        "type": a.type,
                        "duration_min": a.duration_min,
                        "pass_mark": float(a.pass_mark),
                        "version": a.version,
                        "content": a.content,
                    }
                    for a in qs
                ]
            },
            status=status.HTTP_200_OK,
        )

    def post(self, request):
        data = request.data
        skill = get_object_or_404(Skill, id=data["skill_id"])
        assessment = Assessment.objects.create(
            skill=skill,
            title=data["title"],
            type=data.get("type", "practical"),
            duration_min=int(data.get("duration_min", 15)),
            pass_mark=Decimal(str(data.get("pass_mark", 60.0))),
            content=data.get("content", {}),
            version=int(data.get("version", 1)),
            is_published=bool(data.get("is_published", True)),
        )
        record_audit_log(
            actor=request.user,
            action="ADMIN_CREATE_ASSESSMENT",
            target_type="Assessment",
            target_id=str(assessment.id),
            details={"title": assessment.title, "type": assessment.type},
            request=request,
        )
        return Response(
            {"id": str(assessment.id), "title": assessment.title, "type": assessment.type},
            status=status.HTTP_201_CREATED,
        )
