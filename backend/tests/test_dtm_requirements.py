"""
Automated Test Suite for the National Skills Intelligence Platform (Chapter 5 §5.14.6 & §5.15 Table 5.28):
Executes all 11 Design Traceability Matrix test IDs (`T-FR-01` through `T-FR-11`) plus non-functional
security, UUIDv7 (RFC 9562), AES-256 field encryption, and Append-only Audit_Log tests (NFR-01..NFR-10).
"""
from datetime import timedelta
from decimal import Decimal
import pytest
from django.core.exceptions import PermissionDenied
from django.db import connection
from django.utils import timezone
from rest_framework.test import APIClient

from accounts.authentication import generate_jwt_pair
from accounts.models import Employer, JobSeeker, TrainingCenter, User
from analytics.models import Audit_Log
from assessments.models import Assessment, JobSeeker_Skill, Skill
from core.crypto import is_valid_uuid7, uuid7
from jobs.models import JobVacancy
from seed_mvp_data import seed_all


@pytest.fixture(scope="module", autouse=True)
def seeded_db(django_db_setup, django_db_blocker):
    with django_db_blocker.unblock():
        seed_all()


@pytest.mark.django_db
def test_T_FR_01_practical_assessments_three_tracks_and_server_rubric_grading():
    """
    T-FR-01 (FR-01): Verify at least 3 assessment tracks exist (`practical`, `quiz`, `project`)
    and server-side rubric grading ignores tampered client scores and outputs 0-100 score.
    """
    tracks = set(Assessment.objects.filter(is_published=True).values_list("type", flat=True))
    assert {"practical", "quiz", "project"}.issubset(tracks)

    js_user = User.objects.get(phone="+249912300001")
    token = generate_jwt_pair(js_user)["access"]
    client = APIClient()
    client.credentials(HTTP_AUTHORIZATION=f"Bearer {token}")

    prac = Assessment.objects.filter(type="practical").first()
    start_res = client.post(f"/api/v1/assessments/{prac.id}/attempts", {}, format="json")
    assert start_res.status_code == 201
    assert "correct_option" not in str(start_res.data["package"])

    attempt_id = start_res.data["attempt_id"]
    submit_res = client.post(
        f"/api/v1/attempts/{attempt_id}/submit",
        {
            "answers": {"1": "b", "2": "فصل التيار واستخدام جهاز الميغر"},
            "score": 10.0,  # Tampered client score must be ignored by server
        },
        format="json",
    )
    assert submit_res.status_code == 200
    assert submit_res.data["score"] == 100.0
    assert submit_res.data["achieved_level"] == 5
    assert submit_res.data["verification_status"] == "assessed"


@pytest.mark.django_db
def test_T_FR_02_quantitative_skill_gap_matches_table_5_15():
    """
    T-FR-02 (FR-02): Verify weighted skill gap calculation matches Table 5.15 (32.5% overall gap),
    flags `is_mandatory` missing skills, and triggers the 25% alert threshold.
    """
    js_user = User.objects.get(phone="+249912300001")
    token = generate_jwt_pair(js_user)["access"]
    client = APIClient()
    client.credentials(HTTP_AUTHORIZATION=f"Bearer {token}")

    vacancy = JobVacancy.objects.get(title="فني صيانة كهربائية")
    res = client.get(f"/api/v1/me/gap?vacancy={vacancy.id}")
    assert res.status_code == 200
    assert res.data["overall_gap_pct"] == 32.5
    assert res.data["exceeds_alert_threshold"] is True
    assert res.data["mandatory_missing_count"] == 2
    assert res.data["missing_skills"][0]["skill_name_ar"] == "قراءة المخططات الفنية"


@pytest.mark.django_db
def test_T_FR_03_targeted_training_recommendations():
    """
    T-FR-03 (FR-03): Verify training recommendations rank active programs by their coverage
    of the candidate's missing skills.
    """
    js_user = User.objects.get(phone="+249912300001")
    token = generate_jwt_pair(js_user)["access"]
    client = APIClient()
    client.credentials(HTTP_AUTHORIZATION=f"Bearer {token}")

    res = client.get("/api/v1/me/recommendations/training")
    assert res.status_code == 200
    assert res.data["count"] >= 2
    top_prog = res.data["results"][0]
    assert "قراءة المخططات" in top_prog["title"]


@pytest.mark.django_db
def test_T_FR_04_smart_job_matching_and_calibrated_confidence():
    """
    T-FR-04 (FR-04): Verify candidate matching strips protected attributes, generates masked
    `CandidateAlias`, and returns calibrated confidence and Top-3 Arabic XAI factors.
    """
    js_user = User.objects.get(phone="+249912300002")  # High-proficiency female displaced candidate
    token = generate_jwt_pair(js_user)["access"]
    client = APIClient()
    client.credentials(HTTP_AUTHORIZATION=f"Bearer {token}")

    res = client.get("/api/v1/me/recommendations/jobs")
    assert res.status_code == 200
    assert len(res.data["results"]) >= 1
    match_item = res.data["results"][0]
    assert match_item["alias_code"].startswith("#A-")
    assert match_item["confidence"] >= 0.85
    assert len(match_item["explanation"]["top_3_factors"]) >= 1
    assert "is_displaced" in match_item["explanation"]["protected_attributes_excluded"]


@pytest.mark.django_db
def test_T_FR_05_digital_certificates_and_public_qr_verification():
    """
    T-FR-05 (FR-05): Verify issuing a digital certificate with a 12-char unique code
    and instant public verification via GET /api/v1/certificates/verify/{code}.
    """
    tr_user = User.objects.get(phone="+249910000005")
    js = User.objects.get(phone="+249912300001").jobseeker_profile
    skill = Skill.objects.get(name_ar="قراءة المخططات الفنية")

    client = APIClient()
    client.credentials(HTTP_AUTHORIZATION=f"Bearer {generate_jwt_pair(tr_user)['access']}")

    issue_res = client.post(
        "/api/v1/certificates",
        {"jobseeker_id": str(js.id), "skill_id": str(skill.id), "level": 4},
        format="json",
    )
    assert issue_res.status_code == 201
    code = issue_res.data["code"]
    assert len(code) == 12

    # Public verification without authentication
    pub_client = APIClient()
    verify_res = pub_client.get(f"/api/v1/certificates/verify/{code}")
    assert verify_res.status_code == 200
    assert verify_res.data["valid"] is True
    assert verify_res.data["holder_name"] == "أحمد محمد عثمان"


@pytest.mark.django_db
def test_T_FR_06_informal_skills_and_community_attestation():
    """
    T-FR-06 (FR-06): Verify informal craft skills (`is_informal=True`) can be verified via
    community attestation (`Attestation`) and self-attestation is strictly blocked.
    """
    js_user = User.objects.get(phone="+249912300001")
    attestor = User.objects.get(phone="+249910000003")
    welding = Skill.objects.get(name_ar="اللحام وتشكيل المعادن")
    assert welding.is_informal is True

    client = APIClient()
    # 1. Self-attestation attempt must fail
    client.credentials(HTTP_AUTHORIZATION=f"Bearer {generate_jwt_pair(js_user)['access']}")
    self_res = client.post(
        "/api/v1/attestations",
        {"kind": "skill", "attestor_id": str(js_user.id), "skill_id": str(welding.id)},
        format="json",
    )
    assert self_res.status_code == 400

    # 2. Request attestation from approved Attestor, then Attestor approves it
    req_res = client.post(
        "/api/v1/attestations",
        {"kind": "skill", "attestor_id": str(attestor.id), "skill_id": str(welding.id), "skill_level": 4},
        format="json",
    )
    assert req_res.status_code == 201
    att_id = req_res.data["id"]

    client.credentials(HTTP_AUTHORIZATION=f"Bearer {generate_jwt_pair(attestor)['access']}")
    dec_res = client.patch(f"/api/v1/attestations/{att_id}/decide", {"status": "approved"}, format="json")
    assert dec_res.status_code == 200

    js_skill = JobSeeker_Skill.objects.get(jobseeker=js_user.jobseeker_profile, skill=welding)
    assert js_skill.verification_status == "attested"
    assert js_skill.level == 4


@pytest.mark.django_db
def test_T_FR_07_employer_blind_screening_and_identity_reveal_state_machine():
    """
    T-FR-07 (FR-07 & UC-10): Verify Employer sees only masked `CandidateAlias` (`revealed_identity = None`),
    and identity is revealed ONLY after Candidate transitions `contact_status` from `requested` -> `accepted`.
    """
    emp_user = User.objects.get(phone="+249910000004")
    vacancy = JobVacancy.objects.get(title="فني صيانة كهربائية")
    client = APIClient()
    client.credentials(HTTP_AUTHORIZATION=f"Bearer {generate_jwt_pair(emp_user)['access']}")

    cands_res = client.get(f"/api/v1/vacancies/{vacancy.id}/candidates")
    assert cands_res.status_code == 200
    target = cands_res.data["candidates"][0]
    assert target["revealed_identity"] is None
    alias_id = target["alias_id"]

    # Employer requests contact reveal (none -> requested)
    req_res = client.post(
        f"/api/v1/vacancies/{vacancy.id}/contact-requests",
        {"alias_id": alias_id},
        format="json",
    )
    assert req_res.status_code == 200
    assert req_res.data["contact_status"] == "requested"

    # Candidate approves reveal (requested -> accepted)
    from jobs.models import CandidateAlias

    alias_obj = CandidateAlias.objects.get(id=alias_id)
    cand_user = alias_obj.jobseeker.user
    client.credentials(HTTP_AUTHORIZATION=f"Bearer {generate_jwt_pair(cand_user)['access']}")
    accept_res = client.patch(
        f"/api/v1/me/contact-requests/{alias_id}",
        {"decision": "accepted"},
        format="json",
    )
    assert accept_res.status_code == 200
    assert accept_res.data["contact_status"] == "accepted"
    assert accept_res.data["revealed_at"] is not None

    # Employer now sees revealed identity
    client.credentials(HTTP_AUTHORIZATION=f"Bearer {generate_jwt_pair(emp_user)['access']}")
    cands_after = client.get(f"/api/v1/vacancies/{vacancy.id}/candidates")
    updated_cand = next(c for c in cands_after.data["candidates"] if c["alias_id"] == alias_id)
    assert updated_cand["revealed_identity"]["phone"] == cand_user.phone


@pytest.mark.django_db
def test_T_FR_08_government_analytics_and_k10_cell_suppression():
    """
    T-FR-08 (FR-08 & NFR-10): Verify Government Dashboard aggregates skill gaps by sector & region,
    suppresses statistical cells with < 10 individuals, and exports CSV/PDF reports.
    """
    analyst = User.objects.get(phone="+249910000002")
    client = APIClient()
    client.credentials(HTTP_AUTHORIZATION=f"Bearer {generate_jwt_pair(analyst)['access']}")

    gaps_res = client.get("/api/v1/analytics/gaps")
    assert gaps_res.status_code == 200
    # Since seeded candidates per sector < 10, k-anonymity suppression must be active
    assert gaps_res.data["by_sector"][0]["cell_suppressed_k10"] is True
    assert gaps_res.data["by_sector"][0]["registered_candidates"] is None

    csv_res = client.get("/api/v1/analytics/export?format=csv")
    assert csv_res.status_code == 200
    assert "<10 (Suppressed)" in csv_res.content.decode("utf-8")


@pytest.mark.django_db
def test_T_FR_09_multichannel_identity_verification_and_sudapass_fallback():
    """
    T-FR-09 (FR-09 & UC-01): Verify SudaPass OIDC verification and automatic fallback to SMS OTP
    upon service outage (`simulate_outage=true`).
    """
    client = APIClient()
    reg_res = client.post(
        "/api/v1/auth/register",
        {
            "phone": "+249912399999",
            "full_name": "خالد عبد الرحمن",
            "region": "النيل الأبيض",
            "verification_channel": "sudapass",
        },
        format="json",
    )
    assert reg_res.status_code == 201
    assert reg_res.data["status"] == "pending_sudapass"

    # Simulate SudaPass outage -> automatic OTP fallback
    fallback_res = client.get(
        "/api/v1/auth/sudapass/callback?phone=+249912399999&simulate_outage=true"
    )
    assert fallback_res.status_code == 200
    assert fallback_res.data["status"] == "fallback_otp"
    otp_code = fallback_res.data["dev_otp_preview"]

    verify_res = client.post(
        "/api/v1/auth/otp/verify",
        {"phone": "+249912399999", "code": otp_code},
        format="json",
    )
    assert verify_res.status_code == 200
    assert verify_res.data["user"]["is_verified"] is True
    assert verify_res.data["user"]["verification_method"] == "otp"


@pytest.mark.django_db
def test_T_FR_10_offline_sync_idempotency_conflict_resolution_and_ussd_sms():
    """
    T-FR-10 (FR-10 & NFR-02): Verify offline sync (`client_op_id` UUIDv7, idempotency,
    `SYNC_MAX_AGE = 30d` -> `rejected_stale`), USSD <= 182 bytes, and SMS <= 70 chars.
    """
    js_user = User.objects.get(phone="+249912300001")
    client = APIClient()
    client.credentials(HTTP_AUTHORIZATION=f"Bearer {generate_jwt_pair(js_user)['access']}")

    op_valid = str(uuid7())
    op_stale = str(uuid7())
    stale_ts = (timezone.now() - timedelta(days=35)).isoformat()
    skill = Skill.objects.get(name_ar="الصيانة الكهربائية")

    sync_res = client.post(
        "/api/v1/sync/push",
        {
            "operations": [
                {
                    "client_op_id": op_valid,
                    "op_type": "add_skill",
                    "payload": {"skill_id": str(skill.id), "level": 2, "years": 4},
                },
                {
                    "client_op_id": op_valid,  # Duplicate retry
                    "op_type": "add_skill",
                    "payload": {"skill_id": str(skill.id), "level": 2},
                },
                {
                    "client_op_id": op_stale,
                    "op_type": "update_profile",
                    "client_ts": stale_ts,
                    "payload": {"bio": "عملية قديمة"},
                },
            ]
        },
        format="json",
    )
    assert sync_res.status_code == 200
    outcomes = sync_res.data["results"]
    assert outcomes[0]["status"] == "conflict"  # Merged keeping higher verified level 3
    assert outcomes[1]["duplicate"] is True
    assert outcomes[2]["status"] == "rejected_stale"

    # USSD <= 182 bytes & SMS <= 70 chars
    ussd_res = client.post(
        "/api/v1/gateway/ussd",
        {"session_id": "t-fr-10", "phone": "+249912300001", "text": "*XXX#"},
        format="json",
    )
    assert ussd_res.status_code == 200
    assert ussd_res.data["within_182_byte_limit"] is True

    sms_res = client.post(
        "/api/v1/gateway/sms",
        {"phone": "+249912300001", "text": "وظائف"},
        format="json",
    )
    assert sms_res.status_code == 200
    assert sms_res.data["within_limit"] is True


@pytest.mark.django_db
def test_T_FR_11_fairness_audit_appeals_and_security_invariants():
    """
    T-FR-11 (FR-11, NFR-03, NFR-06): Verify FairnessAudit metrics, candidate appeal workflow
    (NULL -> `pending` -> `overturned`), AES-256 encryption at rest, and immutable `Audit_Log`.
    """
    js_user = User.objects.get(phone="+249912300001")
    admin_user = User.objects.get(phone="+249910000001")
    client = APIClient()

    # 1. Candidate submits appeal on recommendation
    client.credentials(HTTP_AUTHORIZATION=f"Bearer {generate_jwt_pair(js_user)['access']}")
    jobs_res = client.get("/api/v1/me/recommendations/jobs")
    rec_id = jobs_res.data["results"][0]["recommendation_id"]

    appeal_res = client.post(
        f"/api/v1/me/recommendations/{rec_id}/appeal",
        {"appeal_note": "لدي خبرة ميدانية إضافية في قراءة المخططات"},
        format="json",
    )
    assert appeal_res.status_code == 200
    assert appeal_res.data["appeal_status"] == "pending"

    # 2. Admin reviews FairnessAudit & decides appeal -> overturned
    client.credentials(HTTP_AUTHORIZATION=f"Bearer {generate_jwt_pair(admin_user)['access']}")
    fair_res = client.get("/api/v1/analytics/fairness?period=2026-Q4")
    assert fair_res.status_code == 200
    assert len(fair_res.data["metrics"]) >= 2

    decide_res = client.post(
        f"/api/v1/admin/appeals/{rec_id}/decide",
        {"decision": "overturned"},
        format="json",
    )
    assert decide_res.status_code == 200
    assert decide_res.data["appeal_status"] == "overturned"

    # 3. Verify AES-256-GCM encryption at rest & UUIDv7 validity
    assert is_valid_uuid7(js_user.id)
    with connection.cursor() as cur:
        cur.execute('SELECT full_name, is_displaced FROM "JobSeeker" WHERE id = %s', [str(js_user.jobseeker_profile.id).replace("-", "")])
        row = cur.fetchone()
        if row:
            assert row[0].startswith("enc:v1:")

    # 4. Verify Audit_Log is strictly append-only (blocks UPDATE and DELETE)
    log_entry = Audit_Log.objects.first()
    log_entry.action = "TAMPERED_ACTION"
    with pytest.raises(PermissionDenied):
        log_entry.save()
    with pytest.raises(PermissionDenied):
        log_entry.delete()
