"""
Offline-First Synchronization Engine & Views for `sync` App (§5.6.3, §5.6.4 State Machine (c), §5.8.1 item 5, §5.12.1 Table 5.19):
- GET  /api/v1/sync/bootstrap (Downloads Skills catalog, sanitized Assessment packages, and active Vacancies for IndexedDB)
- POST /api/v1/sync/push (Batch sync processor with strict UUIDv7 validation, Idempotency via UQ(client_op_id),
  SYNC_MAX_AGE = 30 days & CLOCK_SKEW_TOLERANCE = 5 min window checks, and conflict resolution rules per Table 5.19).
"""
from datetime import datetime, timedelta, timezone as dt_timezone
from decimal import Decimal
import uuid
from django.conf import settings
from django.core.cache import cache
from django.shortcuts import get_object_or_404
from django.utils import timezone
from django.utils.dateparse import parse_datetime
from rest_framework import status
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from rest_framework.views import APIView

from accounts.authentication import record_audit_log
from assessments.models import Assessment, JobSeeker_Assessment, JobSeeker_Skill, Skill
from assessments.views import (
    sanitize_assessment_content_for_client,
    score_assessment_submission,
)
from core.crypto import extract_uuid7_timestamp_ms, is_valid_uuid7
from jobs.models import JobVacancy
from matching.views import _serialize_vacancy_requirements
from sync.models import Sync_Operation


SOURCE_PRIORITY = {
    "certified": 4,
    "assessed": 3,
    "attested": 2,
    "self": 1,
}


def process_single_sync_operation(user, op_data: dict) -> dict:
    """
    Process one offline operation according to §5.8.1 item 5, §5.6.4 State Machine (c), and Table 5.19:
    1) Validate `client_op_id` is a valid RFC 9562 UUIDv7.
    2) Check idempotency: if `client_op_id` already exists in `Sync_Operation`, return cached result without re-executing.
    3) Check operational age window (`SYNC_MAX_AGE = 30 days` & `CLOCK_SKEW_TOLERANCE = 5 minutes`):
       if older than 30 days, persist and return `status = 'rejected_stale'` (never dropped silently).
    4) Apply operation with conflict resolution rules (Table 5.19):
       - `submit_assessment`: Server strictly re-grades answers and ignores client score.
       - `update_profile`: Last-Write-Wins (LWW) based on verified timestamp.
       - `add_skill`: Merges by keeping the highest verified level/source.
    """
    raw_op_id = op_data.get("client_op_id")
    if not raw_op_id or not is_valid_uuid7(raw_op_id):
        return {
            "client_op_id": str(raw_op_id or ""),
            "status": "invalid_uuidv7",
            "message": "المعرّف client_op_id يجب أن يطابق مواصفة UUIDv7 القياسية (RFC 9562).",
        }

    client_op_uuid = uuid.UUID(str(raw_op_id))

    # Block any cross-user IDOR attempt inside operation payload
    op_type = str(op_data.get("op_type", "")).strip()
    payload = op_data.get("payload", {}) or {}
    js = getattr(user, "jobseeker_profile", None)
    spoofed_uid = op_data.get("user_id") or payload.get("user_id") or payload.get("jobseeker_id")
    if spoofed_uid and str(spoofed_uid) not in (str(user.id), str(getattr(js, "id", ""))):
        return {
            "client_op_id": str(client_op_uuid),
            "status": "forbidden_cross_user_op",
            "duplicate": False,
            "message": "غير مصرح بمزامنة عملية تخص مستخدماً آخر (Object-Level RBAC).",
        }

    # Idempotency check (Table 5.19 row 4) strictly scoped to the owning user
    existing = Sync_Operation.objects.filter(client_op_id=client_op_uuid).first()
    if existing:
        if existing.user_id != user.id:
            return {
                "client_op_id": str(client_op_uuid),
                "status": "forbidden_cross_user_op",
                "duplicate": False,
                "message": "المعرّف client_op_id مسجل لمستخدم آخر ولا يُسمح باستعراض نتيجته (Object-Level RBAC).",
            }
        return {
            "client_op_id": str(existing.client_op_id),
            "status": existing.status,
            "duplicate": True,
            "result": existing.result_summary,
            "message": "عملية مكررة (Idempotent) — تم إرجاع النتيجة المخزنة سابقاً دون إعادة تنفيذ.",
        }

    # Extract timestamp from UUIDv7 (first 48 bits in ms) or explicit client_ts
    uuid_ts_ms = extract_uuid7_timestamp_ms(client_op_uuid)
    embedded_dt = datetime.fromtimestamp(uuid_ts_ms / 1000.0, tz=dt_timezone.utc)
    raw_client_ts = op_data.get("client_ts")
    parsed_dt = parse_datetime(str(raw_client_ts)) if raw_client_ts else None
    if parsed_dt and timezone.is_naive(parsed_dt):
        parsed_dt = timezone.make_aware(parsed_dt, dt_timezone.utc)
    client_dt = parsed_dt or embedded_dt

    now = timezone.now()
    max_age_days = getattr(settings, "SYNC_MAX_AGE_DAYS", 30)
    skew_seconds = getattr(settings, "CLOCK_SKEW_TOLERANCE_SECONDS", 300)

    # Check if operation is older than SYNC_MAX_AGE (30 days) -> rejected_stale (Table 5.19 row 5)
    if (now - client_dt) > timedelta(days=max_age_days) or (now - embedded_dt) > timedelta(days=max_age_days):
        summary = {
            "reason": "stale_operation_exceeded_sync_max_age",
            "max_age_days": max_age_days,
            "action_required": "يرجى مراجعة العملية وتأكيد إعادة إرسالها بمعرّف UUIDv7 جديد.",
        }
        sync_rec = Sync_Operation.objects.create(
            client_op_id=client_op_uuid,
            user=user,
            op_type=op_type,
            payload=payload,
            result_summary=summary,
            status="rejected_stale",
            client_ts=client_dt,
        )
        return {
            "client_op_id": str(sync_rec.client_op_id),
            "status": "rejected_stale",
            "duplicate": False,
            "result": summary,
            "message": "تجاوز عمر العملية المخزنة محلياً 30 يوماً (SYNC_MAX_AGE). يرجى تأكيد إعادة إرسالها بمعرّف جديد.",
        }

    # Clamp future clock skew within tolerance (CLOCK_SKEW_TOLERANCE = 5 min)
    clock_skew_warning = False
    if (client_dt - now) > timedelta(seconds=skew_seconds):
        clock_skew_warning = True
        client_dt = now

    js = getattr(user, "jobseeker_profile", None)
    final_status = "applied"
    result_summary = {"clock_skew_adjusted": clock_skew_warning}

    if op_type == "submit_assessment" and js:
        # Rule 1 (Table 5.19): Offline assessment is strictly re-graded on the server; client score is ignored.
        assessment = get_object_or_404(Assessment, id=payload.get("assessment_id"))
        answers = payload.get("answers", {})
        client_claimed_score = payload.get("client_score")
        score, achieved_level, _ = score_assessment_submission(assessment, answers)

        last_att = (
            JobSeeker_Assessment.objects.filter(jobseeker=js, assessment=assessment)
            .order_by("-attempt_number")
            .first()
        )
        next_num = (last_att.attempt_number + 1) if last_att else 1
        attempt = JobSeeker_Assessment.objects.create(
            jobseeker=js,
            assessment=assessment,
            attempt_number=next_num,
            score=score,
            status="graded",
            answers=answers,
            submitted_at=now,
            graded_by="server_offline_sync_engine",
        )

        js_skill, created = JobSeeker_Skill.objects.get_or_create(
            jobseeker=js,
            skill=assessment.skill,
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

        if client_claimed_score is not None and Decimal(str(client_claimed_score)) != score:
            final_status = "conflict"

        result_summary.update(
            {
                "attempt_id": str(attempt.id),
                "server_authoritative_score": float(score),
                "achieved_level": achieved_level,
                "ignored_client_score": client_claimed_score,
            }
        )

    elif op_type == "add_skill" and js:
        # Rule 3 (Table 5.19): Merge skill by keeping highest verified level/source.
        skill = get_object_or_404(Skill, id=payload.get("skill_id"))
        incoming_level = min(5, max(1, int(payload.get("level", 1))))
        incoming_years = max(0, int(payload.get("years", 0)))
        existing_skill = JobSeeker_Skill.objects.filter(jobseeker=js, skill=skill).first()

        if existing_skill:
            existing_prio = SOURCE_PRIORITY.get(existing_skill.source, 1)
            if existing_prio > 1 or existing_skill.level > incoming_level:
                final_status = "conflict"
                existing_skill.level = max(existing_skill.level, incoming_level)
                existing_skill.years = max(existing_skill.years, incoming_years)
                existing_skill.save()
                result_summary.update(
                    {
                        "resolution": "merged_highest_verified_level",
                        "skill_id": str(skill.id),
                        "kept_level": existing_skill.level,
                        "kept_source": existing_skill.source,
                    }
                )
            else:
                existing_skill.level = incoming_level
                existing_skill.years = incoming_years
                existing_skill.save()
                result_summary.update(
                    {"skill_id": str(skill.id), "level": incoming_level}
                )
        else:
            JobSeeker_Skill.objects.create(
                jobseeker=js,
                skill=skill,
                level=incoming_level,
                years=incoming_years,
                source="self",
                verification_status="unverified",
            )
            result_summary.update({"skill_id": str(skill.id), "level": incoming_level})

    elif op_type == "update_profile" and js:
        # Rule 2 (Table 5.19): Last-Write-Wins (LWW) for profile fields.
        for field in ("full_name", "education_level", "years_experience", "bio"):
            if field in payload:
                setattr(js, field, payload[field])
        if "region" in payload:
            user.region = payload["region"]
            user.save(update_fields=["region"])
        js.save()
        result_summary.update({"resolution": "last_write_wins_applied"})

    sync_rec = Sync_Operation.objects.create(
        client_op_id=client_op_uuid,
        user=user,
        op_type=op_type,
        payload=payload,
        result_summary=result_summary,
        status=final_status,
        client_ts=client_dt,
    )

    return {
        "client_op_id": str(sync_rec.client_op_id),
        "status": sync_rec.status,
        "duplicate": False,
        "result": result_summary,
    }


class SyncBootstrapView(APIView):
    """
    Table 5.13 & §5.12.1: GET /api/v1/sync/bootstrap
    Downloads initial offline bundle for PWA IndexedDB storage:
    1) National Skills Catalog
    2) Published Assessment packages (sanitized without answer keys)
    3) Open Job Vacancies
    """

    permission_classes = [IsAuthenticated]

    def get(self, request):
        skills = [
            {
                "id": str(s.id),
                "code": s.code,
                "name_ar": s.name_ar,
                "name_en": s.name_en,
                "category": s.category,
                "specialization": s.specialization,
                "is_informal": s.is_informal,
            }
            for s in Skill.objects.all()
        ]
        assessments = [
            {
                "id": str(a.id),
                "skill_id": str(a.skill_id),
                "skill_name_ar": a.skill.name_ar,
                "skill_name_en": a.skill.name_en,
                "specialization": a.specialization or a.skill.specialization,
                "is_attestation": a.is_attestation,
                "title": a.title_ar or a.title,
                "title_ar": a.title_ar or a.title,
                "title_en": a.title_en or a.title,
                "type": a.type,
                "duration_min": a.duration_min,
                "pass_mark": float(a.pass_mark),
                "version": a.version,
                "package": sanitize_assessment_content_for_client(a.content),
            }
            for a in Assessment.objects.filter(is_published=True).select_related("skill")
        ]
        vacancies = [
            {
                "id": str(v.id),
                "title": v.title,
                "title_ar": v.title,
                "title_en": v.title_en or v.title,
                "employer_name": v.employer.org_name,
                "region": v.region,
                "sector": v.sector,
                "specialization": v.specialization,
                "required_skills": _serialize_vacancy_requirements(v),
            }
            for v in JobVacancy.objects.filter(status="open")
            .select_related("employer")
            .prefetch_related("required_skills__skill")
        ]

        return Response(
            {
                "bootstrap_timestamp": timezone.now().isoformat(),
                "sync_max_age_days": getattr(settings, "SYNC_MAX_AGE_DAYS", 30),
                "skills": skills,
                "assessments": assessments,
                "vacancies": vacancies,
            },
            status=status.HTTP_200_OK,
        )


class SyncPushBatchView(APIView):
    """
    UC-23 & Table 5.13 / §5.12.1: POST /api/v1/sync/push
    Accepts a batch of offline operations queued in IndexedDB, enforces idempotency via `client_op_id`,
    applies conflict resolution rules (Table 5.19), and returns per-operation statuses (`applied`, `conflict`, `rejected_stale`).
    """

    permission_classes = [IsAuthenticated]

    def post(self, request):
        if request.user.role not in ("jobseeker", "admin"):
            return Response(
                {"code": "FORBIDDEN", "message": "مزامنة العمليات المحلية متاحة للباحثين عن عمل فقط."},
                status=status.HTTP_403_FORBIDDEN,
            )
        target_uid = request.data.get("user_id") or request.query_params.get("user_id")
        if target_uid and str(target_uid) != str(request.user.id):
            return Response(
                {"code": "FORBIDDEN", "message": "غير مصرح بدفع حزمة مزامنة باسم مستخدم آخر (Object-Level RBAC)."},
                status=status.HTTP_403_FORBIDDEN,
            )
        operations = request.data.get("operations", [])
        if not isinstance(operations, list):
            return Response(
                {"code": "VALIDATION_ERROR", "message": "الحقل operations يجب أن يكون قائمة عمليات."},
                status=status.HTTP_400_BAD_REQUEST,
            )

        outcomes = [process_single_sync_operation(request.user, op) for op in operations]
        cache.clear()
        record_audit_log(
            actor=request.user,
            action="OFFLINE_SYNC_PUSH_BATCH",
            target_type="Sync_Operation",
            target_id=str(request.user.id),
            details={"operations_count": len(outcomes)},
            request=request,
        )
        return Response(
            {
                "processed_count": len(outcomes),
                "results": outcomes,
            },
            status=status.HTTP_200_OK,
        )
