"""
الاختبار الشامل لمنصة ذكاء المهارات الوطنية (NSIS — National Skills Intelligence Platform)
يغطي كافة المتطلبات الـ 11 المطلوبة:
1. مطابقة اسم المنصة الرسمي للمستندات: «منصة ذكاء المهارات الوطنية».
2. منطق مطابقة المهارات وحساب الفجوات (Skill Gap Analysis).
3. صلاحيات المستخدمين (RBAC & Object-Level IDOR Protection).
4. عزل جلسات تسجيل الدخول ومسح بيانات وتوكن الحساب السابق.
5. المدخلات الشاذة (Edge Cases: ملف فارغ من المهارات أو مهارات غير معروفة — بدون Error 500).
6. دقة التنبؤ واتساقه (Accuracy, Macro F1-Score, ROC-AUC, RMSE) وعدم وجود تسرب بيانات (Zero Data Leakage).
7. الحماية من ثغرات الحقن (SQL Injection) والبرمجة عبر المواقع (XSS).
8. منع كشف البيانات الحساسة (عدم إرجاع كلمات المرور المشفرة أو المفاتيح السرية في JSON).
9. إعدادات البيئة الآمنة (DEBUG = False افتراضياً وحظر رفع .env في .gitignore).
10. سرعة استجابة الـ API (< 200ms) وكفاءة الاستعلامات (منع N+1 Queries عبر select_related/prefetch_related + Redis Cache).
11. السيناريو الكامل من واجهة المستخدم حتى قاعدة البيانات وخدمة الذكاء الاصطناعي (FastAPI / Scikit-learn GBDT):
    (تسجيل حساب -> إضافة مهارات -> استلام توصية وفجوة مهارية -> التقديم وإبداء الاهتمام بفرصة عمل).
"""
from decimal import Decimal
from pathlib import Path
import time
import pytest
from django.conf import settings
from django.core.cache import cache
from django.db import connection
from django.test.utils import CaptureQueriesContext
from fastapi.testclient import TestClient as FastAPITestClient
from rest_framework.test import APIClient

from accounts.models import Consent, Employer, JobSeeker, TrainingCenter, User
from ai_service.main import app as fastapi_app
from assessments.models import JobSeeker_Skill, Skill
from core.ratelimit import reset_rate_limits
from jobs.models import CandidateAlias, JobVacancy, JobVacancy_Skill
from matching.engine import compute_skill_gap, evaluate_model_performance_and_leakage
from matching.models import Match_Result
from training.models import TrainingProgram, TrainingProgram_Skill

PROJECT_ROOT = Path(__file__).resolve().parent.parent


@pytest.fixture(autouse=True)
def clear_cache_between_tests():
    cache.clear()
    reset_rate_limits()


@pytest.fixture
def seeded_env(db):
    """Prepare skills, approved employer, open vacancy, and training program."""
    s_elec = Skill.objects.create(
        name_ar="الصيانة الكهربائية",
        name_en="Electrical Maintenance",
        category="الكهرباء والطاقة",
        is_informal=True,
    )
    s_blue = Skill.objects.create(
        name_ar="قراءة المخططات الفنية",
        name_en="Blueprint Reading",
        category="الهندسة",
        is_informal=False,
    )
    s_safe = Skill.objects.create(
        name_ar="السلامة المهنية",
        name_en="Occupational Safety",
        category="السلامة",
        is_informal=False,
    )

    emp_user = User.objects.create_user(
        phone="+249910000004",
        password="Employer@2026",
        role="employer",
        region="الخرطوم",
        is_verified=True,
    )
    emp = Employer.objects.create(
        user=emp_user,
        org_name="شركة الخدمات المتكاملة والإنشاءات",
        sector="الكهرباء والطاقة",
        region="الخرطوم",
        size_band="large",
        is_approved=True,
    )

    vac = JobVacancy.objects.create(
        employer=emp,
        title="فني صيانة كهربائية ولوحات تحكم",
        description="صيانة لوحات التوزيع وقراءة المخططات.",
        region="الخرطوم",
        sector="الكهرباء والطاقة",
        status="open",
    )
    JobVacancy_Skill.objects.create(
        vacancy=vac, skill=s_elec, required_level=4, weight=Decimal("0.50"), is_mandatory=True
    )
    JobVacancy_Skill.objects.create(
        vacancy=vac, skill=s_blue, required_level=3, weight=Decimal("0.30"), is_mandatory=True
    )
    JobVacancy_Skill.objects.create(
        vacancy=vac, skill=s_safe, required_level=2, weight=Decimal("0.20"), is_mandatory=False
    )

    tc_user = User.objects.create_user(
        phone="+249910000005",
        password="Trainer@2026",
        role="trainer",
        region="الخرطوم",
        is_verified=True,
    )
    tc = TrainingCenter.objects.create(
        user=tc_user,
        name="مركز التدريب المهني السوداني الكوري (KOICA VTC)",
        region="الخرطوم",
        accreditation_no="KOICA-SD-001",
        is_approved=True,
    )
    prog = TrainingProgram.objects.create(
        center=tc,
        title="دورة قراءة المخططات الكهربائية وصيانة اللوحات",
        mode="onsite",
        duration_weeks=2,
        duration_hours=30,
        region="الخرطوم",
        is_active=True,
    )
    TrainingProgram_Skill.objects.create(program=prog, skill=s_blue, level_gained=3)
    TrainingProgram_Skill.objects.create(program=prog, skill=s_elec, level_gained=4)

    analyst_user = User.objects.create_user(
        phone="+249910000002",
        password="Analyst@2026",
        role="analyst",
        region="الخرطوم",
        is_verified=True,
    )
    admin_user = User.objects.create_superuser(
        phone="+249910000001",
        password="Admin@2026",
        region="الخرطوم",
    )

    return {
        "skills": {"elec": s_elec, "blue": s_blue, "safe": s_safe},
        "employer_user": emp_user,
        "employer": emp,
        "vacancy": vac,
        "program": prog,
        "analyst_user": analyst_user,
        "admin_user": admin_user,
    }


# =============================================================================
# 1. التحقق من اسم المنصة الرسمي وفق المستندات («منصة ذكاء المهارات الوطنية»)
# =============================================================================
def test_01_platform_official_name_compliance():
    index_html = (PROJECT_ROOT / "frontend" / "index.html").read_text(encoding="utf-8")
    app_js = (PROJECT_ROOT / "frontend" / "app.js").read_text(encoding="utf-8")
    assert "منصة ذكاء المهارات الوطنية" in index_html
    assert "منصة ذكاء المهارات الوطنية" in app_js
    assert "المنصة الوطنية لمعلومات المهارات" not in index_html
    assert "المنصة الوطنية لمعلومات المهارات" not in app_js


# =============================================================================
# 2. اختبار منطق مطابقة المهارات وحساب الفجوات (Skill Gap Analysis)
# =============================================================================
def test_02_skill_gap_and_matching_mathematical_logic(seeded_env):
    reqs = [
        {"skill_id": "s1", "skill_name_ar": "الصيانة الكهربائية", "required_level": 4, "weight": 0.50, "is_mandatory": True},
        {"skill_id": "s2", "skill_name_ar": "قراءة المخططات الفنية", "required_level": 3, "weight": 0.30, "is_mandatory": True},
        {"skill_id": "s3", "skill_name_ar": "السلامة المهنية", "required_level": 2, "weight": 0.20, "is_mandatory": False},
    ]
    # Candidate has s1=3 (gap = 1/4 = 0.25, weighted = 0.125), s2=1 (gap = 2/3 = 0.6667, weighted = 0.20), s3=2 (gap = 0)
    # Total expected gap = 0.125 + 0.20 + 0 = 0.325 (32.5%)
    cand_skills = {
        "s1": {"level": 3, "source": "assessed", "name_ar": "الصيانة الكهربائية"},
        "s2": {"level": 1, "source": "self", "name_ar": "قراءة المخططات الفنية"},
        "s3": {"level": 2, "source": "attested", "name_ar": "السلامة المهنية"},
    }
    report = compute_skill_gap(cand_skills, reqs)
    assert report["overall_gap"] == pytest.approx(0.325, abs=1e-3)
    assert report["overall_gap_pct"] == pytest.approx(32.5, abs=0.1)
    assert report["exceeds_alert_threshold"] is True  # 32.5% > 25%
    assert report["mandatory_missing_count"] == 2
    # Missing skills sorted by mandatory & weighted contribution: s2 (0.20) before s1 (0.125)
    assert report["missing_skills"][0]["skill_id"] == "s2"
    assert report["missing_skills"][1]["skill_id"] == "s1"


# =============================================================================
# 3. اختبار صلاحيات المستخدمين (RBAC & Object-Level IDOR Protection)
# =============================================================================
def test_03_rbac_and_idor_protection(seeded_env):
    client = APIClient()

    # Create two distinct JobSeekers
    u1 = User.objects.create_user(phone="+249912300001", password="JobSeeker1@2026", role="jobseeker", is_verified=True)
    js1 = JobSeeker.objects.create(user=u1, full_name="أحمد محمد عثمان")
    sk1 = JobSeeker_Skill.objects.create(jobseeker=js1, skill=seeded_env["skills"]["elec"], level=3)

    u2 = User.objects.create_user(phone="+249912300002", password="JobSeeker2@2026", role="jobseeker", is_verified=True)
    js2 = JobSeeker.objects.create(user=u2, full_name="فاطمة عبد الله آدم")
    sk2 = JobSeeker_Skill.objects.create(jobseeker=js2, skill=seeded_env["skills"]["safe"], level=4)

    # Authenticate as JobSeeker 1
    login_resp = client.post("/api/v1/auth/login", {"phone": "+249912300001", "password": "JobSeeker1@2026"}, format="json")
    assert login_resp.status_code == 200
    token1 = login_resp.data["access"]
    client.credentials(HTTP_AUTHORIZATION=f"Bearer {token1}")

    # 3.a) JobSeeker CANNOT publish a vacancy (Employer/Admin only)
    r_post_vac = client.post("/api/v1/vacancies", {"title": "اختراق", "required_skills": []}, format="json")
    assert r_post_vac.status_code == 403

    # 3.b) JobSeeker CANNOT view Employer's masked candidates list
    r_cands = client.get(f"/api/v1/vacancies/{seeded_env['vacancy'].id}/candidates")
    assert r_cands.status_code == 403

    # 3.c) JobSeeker CANNOT access Government Analyst dashboard
    r_gov = client.get("/api/v1/analytics/gaps")
    assert r_gov.status_code == 403

    # 3.d) JobSeeker CANNOT access Admin Audit Logs or User Approvals
    r_audit = client.get("/api/v1/admin/audit-logs")
    assert r_audit.status_code == 403
    r_approve = client.patch(f"/api/v1/admin/users/{u2.id}/approval", {"is_approved": True}, format="json")
    assert r_approve.status_code == 403

    # 3.e) JobSeeker 1 CANNOT modify JobSeeker 2's profile (IDOR attempt)
    r_idor_prof = client.patch("/api/v1/me/profile", {"user_id": str(u2.id), "full_name": "مخترق"}, format="json")
    assert r_idor_prof.status_code == 403
    js2.refresh_from_db()
    assert js2.full_name == "فاطمة عبد الله آدم"

    # 3.f) JobSeeker 1 CANNOT add or delete skills on JobSeeker 2's profile (IDOR attempt)
    r_idor_add_skill = client.post(
        "/api/v1/me/skills",
        {"jobseeker_id": str(js2.id), "skill_id": str(seeded_env["skills"]["blue"].id), "level": 5},
        format="json",
    )
    assert r_idor_add_skill.status_code == 403

    r_idor_del_skill = client.delete(f"/api/v1/me/skills?id={sk2.id}")
    assert r_idor_del_skill.status_code == 403
    assert JobSeeker_Skill.objects.filter(id=sk2.id).exists()

    # 3.g) Multi-tenant isolation: Employer B only sees its own vacancies and cannot view Employer A's candidates
    emp_b_user = User.objects.create_user(phone="+249910000014", password="EmployerB@2026", role="employer", is_verified=True)
    emp_b = Employer.objects.create(user=emp_b_user, org_name="شركة الطاقة المتجددة السودانية", sector="الطاقة", region="بورتسودان", is_approved=True)
    vac_b = JobVacancy.objects.create(employer=emp_b, title="مهندس طاقة شمسية", region="بورتسودان", sector="الطاقة", status="open")
    JobVacancy_Skill.objects.create(vacancy=vac_b, skill=seeded_env["skills"]["elec"], required_level=4, weight=Decimal("1.00"), is_mandatory=True)

    # JobSeeker sees BOTH open vacancies
    js_vacs = client.get("/api/v1/vacancies").data["results"]
    assert len(js_vacs) == 2

    # Employer B logs in -> only sees vac_b in GET /api/v1/vacancies, and gets 403 on Employer A's candidates
    emp_b_token = client.post("/api/v1/auth/login", {"phone": "+249910000014", "password": "EmployerB@2026"}, format="json").data["access"]
    client.credentials(HTTP_AUTHORIZATION=f"Bearer {emp_b_token}")
    emp_b_vacs = client.get("/api/v1/vacancies").data["results"]
    assert len(emp_b_vacs) == 1
    assert emp_b_vacs[0]["id"] == str(vac_b.id)
    assert client.get(f"/api/v1/vacancies/{seeded_env['vacancy'].id}/candidates").status_code == 403

    # 3.h) Multi-tenant isolation: Trainer B only sees its own training programs
    tc_b_user = User.objects.create_user(phone="+249910000015", password="TrainerB@2026", role="trainer", is_verified=True)
    tc_b = TrainingCenter.objects.create(user=tc_b_user, name="معهد بورتسودان التقني", region="بورتسودان", accreditation_no="PTS-002", is_approved=True)
    prog_b = TrainingProgram.objects.create(center=tc_b, title="دورة الطاقة الشمسية التطبيقية", mode="onsite", region="بورتسودان", is_active=True)

    tc_b_token = client.post("/api/v1/auth/login", {"phone": "+249910000015", "password": "TrainerB@2026"}, format="json").data["access"]
    client.credentials(HTTP_AUTHORIZATION=f"Bearer {tc_b_token}")
    tc_b_progs = client.get("/api/v1/programs").data["results"]
    assert len(tc_b_progs) == 1
    assert tc_b_progs[0]["id"] == str(prog_b.id)


# =============================================================================
# 4. حل مشكلة جلسات تسجيل الدخول وعزل بيانات الحسابات المتعاقبة
# =============================================================================
def test_04_login_session_isolation_between_accounts(seeded_env):
    client = APIClient()

    # User A has 2 skills
    u_a = User.objects.create_user(phone="+249912300011", password="UserA@2026", role="jobseeker", is_verified=True)
    js_a = JobSeeker.objects.create(user=u_a, full_name="مستخدم أ")
    JobSeeker_Skill.objects.create(jobseeker=js_a, skill=seeded_env["skills"]["elec"], level=4)
    JobSeeker_Skill.objects.create(jobseeker=js_a, skill=seeded_env["skills"]["safe"], level=3)

    # User B is a newly registered user with 0 skills
    u_b = User.objects.create_user(phone="+249912300022", password="UserB@2026", role="jobseeker", is_verified=True)
    JobSeeker.objects.create(user=u_b, full_name="مستخدم ب جديد")

    # Login as User A
    resp_a = client.post("/api/v1/auth/login", {"phone": "+249912300011", "password": "UserA@2026"}, format="json")
    token_a = resp_a.data["access"]
    client.credentials(HTTP_AUTHORIZATION=f"Bearer {token_a}")
    skills_a = client.get("/api/v1/me/skills").data["results"]
    assert len(skills_a) == 2

    # Switch session to User B
    resp_b = client.post("/api/v1/auth/login", {"phone": "+249912300022", "password": "UserB@2026"}, format="json")
    token_b = resp_b.data["access"]
    assert token_a != token_b
    assert resp_b.data["user"]["id"] == str(u_b.id)
    assert resp_b.data["user"]["full_name"] == "مستخدم ب جديد"

    # Replace token in client (simulating resetPreviousSessionAndLoadAccount)
    client.credentials(HTTP_AUTHORIZATION=f"Bearer {token_b}")
    prof_b = client.get("/api/v1/me/profile").data
    skills_b_resp = client.get("/api/v1/me/skills").data

    assert prof_b["id"] == str(u_b.id)
    assert prof_b["jobseeker"]["full_name"] == "مستخدم ب جديد"
    assert len(skills_b_resp["results"]) == 0
    assert skills_b_resp["is_empty_profile"] is True

    # Also verify frontend session reset helper exists in app.js
    app_js = (PROJECT_ROOT / "frontend" / "app.js").read_text(encoding="utf-8")
    assert "resetPreviousSessionAndLoadAccount" in app_js
    assert "buildIsolatedSkillsForUser" in app_js


# =============================================================================
# 5. اختبار المدخلات الشاذة (Edge Cases: ملف فارغ من المهارات أو مهارات غير معروفة)
# =============================================================================
def test_05_edge_cases_empty_profile_and_unknown_skills_no_500(seeded_env):
    client = APIClient()
    fastapi_client = FastAPITestClient(fastapi_app)

    # Create a user with an empty skill profile (0 skills)
    u_empty = User.objects.create_user(phone="+249912399999", password="EmptyUser@2026", role="jobseeker", is_verified=True)
    JobSeeker.objects.create(user=u_empty, full_name="باحث بملف فارغ")
    token = client.post("/api/v1/auth/login", {"phone": "+249912399999", "password": "EmptyUser@2026"}, format="json").data["access"]
    client.credentials(HTTP_AUTHORIZATION=f"Bearer {token}")

    # 5.a) Empty skill profile on /api/v1/me/gap -> HTTP 200 (never 500), overall_gap = 100%, cold_start = True
    gap_resp = client.get("/api/v1/me/gap")
    assert gap_resp.status_code == 200
    assert gap_resp.data["overall_gap_pct"] == 100.0
    assert gap_resp.data["is_cold_start"] is True
    assert len(gap_resp.data["general_recommendations_ar"]) >= 1

    # 5.b) Empty skill profile on /api/v1/me/recommendations/jobs -> HTTP 200 with cold-start explanation
    jobs_resp = client.get("/api/v1/me/recommendations/jobs")
    assert jobs_resp.status_code == 200
    assert len(jobs_resp.data["results"]) >= 1
    assert jobs_resp.data["results"][0]["explanation"]["is_cold_start"] is True

    # 5.c) Submitting an unknown skill to POST /api/v1/me/skills -> HTTP 200 graceful fallback (never 500)
    unknown_skill_resp = client.post(
        "/api/v1/me/skills",
        {"skill_name_ar": "مهارة فضائية غير معروفة 999", "level": 3},
        format="json",
    )
    assert unknown_skill_resp.status_code == 200
    assert unknown_skill_resp.data["status"] == "unrecognized_skill_fallback"
    assert len(unknown_skill_resp.data["general_recommendations_ar"]) >= 1

    # 5.d) FastAPI microservice direct test with malformed/unknown skills, empty lists, None, extreme levels
    fa_gap = fastapi_client.post(
        "/v1/gap",
        json={
            "candidate_skills": ["مهارة غير معروفة أ", {"name_ar": "مهارة خيالية ب", "level": -99}],
            "required_skills": [
                {"skill_id": "s1", "skill_name_ar": "الصيانة الكهربائية", "required_level": 4, "weight": 1.0}
            ],
        },
    )
    assert fa_gap.status_code == 200
    fa_data = fa_gap.json()
    assert fa_data["is_cold_start"] is True
    assert "مهارة غير معروفة أ" in fa_data["unrecognized_skills"]


# =============================================================================
# 6. دقة التنبؤ واتساقه وعدم وجود تسرب بيانات (Zero Data Leakage & Accuracy/F1/RMSE)
# =============================================================================
def test_06_model_accuracy_f1_rmse_and_zero_data_leakage(seeded_env):
    metrics = evaluate_model_performance_and_leakage()

    # Verify Zero Data Leakage between train and test candidate groups
    leakage = metrics["data_leakage_audit"]
    assert leakage["shared_candidates_between_train_and_test"] == 0
    assert leakage["zero_candidate_leakage_verified"] is True
    assert leakage["calibrator_fitted_on_train_only"] is True
    assert "full_name" in leakage["protected_attributes_stripped"]
    assert "gender" in leakage["protected_attributes_stripped"]
    assert "national_id" in leakage["protected_attributes_stripped"]

    # Verify Classification & Regression & Calibration performance bounds
    clf_m = metrics["classification_metrics"]
    reg_m = metrics["regression_and_calibration_metrics"]
    assert clf_m["accuracy"] >= 0.85
    assert clf_m["macro_f1_score"] >= 0.84
    assert clf_m["roc_auc"] >= 0.90
    assert reg_m["rmse"] <= 0.12
    assert reg_m["brier_score"] <= 0.10
    assert metrics["consistency_audit"]["monotonicity_consistency_pct"] == 100.0


# =============================================================================
# 7. اختبار الحماية من ثغرات الحقن (SQL Injection) والبرمجة عبر المواقع (XSS)
# =============================================================================
def test_07_sqli_and_xss_protection(seeded_env):
    client = APIClient()

    # 7.a) SQL Injection in login body
    sqli_login = client.post(
        "/api/v1/auth/login",
        {"phone": "' OR '1'='1' --", "password": "any"},
        format="json",
    )
    assert sqli_login.status_code == 400
    assert sqli_login.json()["code"] == "WAF_SQLI_BLOCKED"

    # 7.b) SQL Injection in query parameter
    sqli_query = client.get("/api/v1/skills?q=elec' UNION SELECT phone, password_hash FROM User--")
    assert sqli_query.status_code == 400
    assert sqli_query.json()["code"] == "WAF_SQLI_BLOCKED"

    # 7.c) XSS payload in registration body
    xss_reg = client.post(
        "/api/v1/auth/register",
        {
            "phone": "+249912388888",
            "password": "SafePassword@2026",
            "full_name": "<script>alert(document.cookie)</script>",
            "role": "jobseeker",
        },
        format="json",
    )
    assert xss_reg.status_code == 400
    assert xss_reg.json()["code"] == "WAF_XSS_BLOCKED"
    assert User.objects.count() >= 4  # User table untouched


# =============================================================================
# 8. اختبار منع كشف البيانات الحساسة في استجابات JSON
# =============================================================================
def test_08_no_sensitive_data_exposed_in_json_responses(seeded_env):
    client = APIClient()
    u = User.objects.create_user(phone="+249912377777", password="SecretPass@2026", role="jobseeker", is_verified=True)
    JobSeeker.objects.create(user=u, full_name="طارق عبد الرحمن")

    login_res = client.post("/api/v1/auth/login", {"phone": "+249912377777", "password": "SecretPass@2026"}, format="json")
    assert login_res.status_code == 200
    client.credentials(HTTP_AUTHORIZATION=f"Bearer {login_res.data['access']}")

    prof_res = client.get("/api/v1/me/profile")
    skills_res = client.get("/api/v1/skills")

    forbidden_keys = {"password", "password_hash", "secret_key", "field_encryption_key", "code_hash"}
    for resp in (login_res, prof_res, skills_res):
        raw_str = str(resp.json()).lower()
        for fk in forbidden_keys:
            assert f"'{fk}':" not in raw_str
            assert f'"{fk}":' not in raw_str
        assert "secretpass@2026" not in raw_str
        assert "argon2" not in raw_str


# =============================================================================
# 9. اختبار إعدادات البيئة (DEBUG = False وعدم رفع .env إلى GitHub وملف Docker)
# =============================================================================
def test_09_environment_security_and_docker_readiness():
    # Verify DEBUG is False by default
    assert settings.DEBUG is False

    # Verify .gitignore blocks .env
    gitignore_text = (PROJECT_ROOT / ".gitignore").read_text(encoding="utf-8")
    assert ".env" in gitignore_text
    assert "!.env.example" in gitignore_text
    assert (PROJECT_ROOT / ".env.example").is_file()

    # Verify docker-compose.yml has valid service_started/service_healthy and DJANGO_DEBUG: "False"
    dc_text = (PROJECT_ROOT / "docker-compose.yml").read_text(encoding="utf-8")
    assert "service_Started" not in dc_text
    assert 'DJANGO_DEBUG: "False"' in dc_text
    assert "REDIS_URL: redis://redis:6379/1" in dc_text


# =============================================================================
# 10. اختبار سرعة استجابة الـ API (< 200ms) وكفاءة الاستعلامات (منع N+1 + Redis Cache)
# =============================================================================
def test_10_api_latency_and_query_efficiency_n_plus_1_prevention(seeded_env):
    client = APIClient()

    # First call populates cache; second call hits cache with 0 DB queries and < 50ms latency
    t0 = time.perf_counter()
    res1 = client.get("/api/v1/skills")
    t1_ms = (time.perf_counter() - t0) * 1000.0
    assert res1.status_code == 200
    assert t1_ms < 200.0
    assert float(res1["X-Response-Time-Ms"]) < 200.0

    with CaptureQueriesContext(connection) as ctx_cached:
        t_cache_start = time.perf_counter()
        res2 = client.get("/api/v1/skills")
        t_cache_ms = (time.perf_counter() - t_cache_start) * 1000.0
    assert res2.status_code == 200
    assert len(ctx_cached.captured_queries) == 0  # Served directly from cache!
    assert t_cache_ms < 50.0


# =============================================================================
# 11. اختبار السيناريو الكامل من التسجيل حتى التقديم على فرصة عمل (E2E Flow)
# =============================================================================
def test_11_full_e2e_scenario_register_skills_ai_recommendation_and_apply(seeded_env):
    client = APIClient()

    # Step 1: Register a new JobSeeker account
    reg_resp = client.post(
        "/api/v1/auth/register",
        {
            "phone": "+249912355555",
            "password": "SudanE2E@2026!",
            "full_name": "وليد بابكر دفع الله",
            "role": "jobseeker",
            "region": "الخرطوم",
            "education_level": "بكالوريوس هندسة كهربائية",
            "years_experience": 3,
            "verification_channel": "otp",
            "consents": ["matching", "training", "analytics"],
        },
        format="json",
    )
    assert reg_resp.status_code == 201
    otp_code = reg_resp.data["dev_otp_preview"]

    # Step 2: Verify OTP & receive JWT tokens
    ver_resp = client.post(
        "/api/v1/auth/otp/verify",
        {"phone": "+249912355555", "code": otp_code},
        format="json",
    )
    assert ver_resp.status_code == 200
    access_token = ver_resp.data["access"]
    client.credentials(HTTP_AUTHORIZATION=f"Bearer {access_token}")

    # Step 3: Add skills to JobSeeker profile
    s_elec_id = str(seeded_env["skills"]["elec"].id)
    s_safe_id = str(seeded_env["skills"]["safe"].id)

    add1 = client.post("/api/v1/me/skills", {"skill_id": s_elec_id, "level": 4, "years": 3}, format="json")
    add2 = client.post("/api/v1/me/skills", {"skill_id": s_safe_id, "level": 2, "years": 2}, format="json")
    assert add1.status_code == 201
    assert add2.status_code == 201

    # Step 4: Get Skill Gap Analysis & AI Job Recommendations & Training Recommendations
    gap_resp = client.get(f"/api/v1/me/gap?vacancy={seeded_env['vacancy'].id}")
    assert gap_resp.status_code == 200
    # Elec (w=0.5, 4/4 -> gap 0), Safe (w=0.2, 2/2 -> gap 0), Blue (w=0.3, 0/3 -> gap 1.0 * 0.3 = 0.30 = 30%)
    assert gap_resp.data["overall_gap_pct"] == pytest.approx(30.0, abs=0.1)

    train_resp = client.get(f"/api/v1/me/recommendations/training?vacancy={seeded_env['vacancy'].id}")
    assert train_resp.status_code == 200
    assert train_resp.data["count"] >= 1

    rec_resp = client.get("/api/v1/me/recommendations/jobs")
    assert rec_resp.status_code == 200
    assert len(rec_resp.data["results"]) >= 1
    top_match = rec_resp.data["results"][0]
    assert top_match["vacancy_id"] == str(seeded_env["vacancy"].id)
    assert top_match["score"] > 0.65
    assert len(top_match["explanation"]["top_3_factors"]) >= 1

    # Step 5: Apply / Express Interest in the matched vacancy (generates blind CandidateAlias #A-XXXX)
    apply_resp = client.post(f"/api/v1/me/vacancies/{seeded_env['vacancy'].id}/interest")
    assert apply_resp.status_code == 200
    assert apply_resp.data["interest_expressed"] is True
    alias_code = apply_resp.data["alias_code"]
    assert alias_code.startswith("#A-")

    # Verify in database that Match_Result and CandidateAlias are persisted
    assert Match_Result.objects.filter(vacancy=seeded_env["vacancy"]).exists()
    assert CandidateAlias.objects.filter(alias_code=alias_code, interest_expressed=True).exists()


# =============================================================================
# 12. اختبار استعادة الحساب وإعادة تعيين كلمة المرور الهجينة (OTP / Biometric)
# =============================================================================
def test_12_smart_hybrid_password_reset_flow(seeded_env):
    from analytics.models import Audit_Log

    client = APIClient()
    u = User.objects.create_user(
        phone="+249912300001",
        password="OldPassword@2026",
        role="jobseeker",
        is_verified=True,
        national_id_verified="19980415231",
    )
    JobSeeker.objects.create(user=u, full_name="أحمد محمد عثمان")

    # 12.a) Reject password containing Arabic characters or missing complexity rules
    bad_arabic_pwd = client.post(
        "/api/v1/auth/password-reset",
        {
            "identifier": "ahmed_sd",
            "national_id": "19980415231",
            "verification_method": "otp",
            "new_password": "كلمةPass@123",
        },
        format="json",
    )
    assert bad_arabic_pwd.status_code == 400

    # 12.b) Reject mismatched national_id
    bad_nid = client.post(
        "/api/v1/auth/password-reset",
        {
            "identifier": "+249912300001",
            "national_id": "00000000000",
            "verification_method": "biometric",
            "new_password": "NewStrongPassword@2026!",
        },
        format="json",
    )
    assert bad_nid.status_code == 400

    # 12.c) Trigger brute-force failed attempts, then reset password via biometric verification
    for _ in range(5):
        client.post("/api/v1/auth/login", {"phone": "+249912300001", "password": "WrongPassword!1"}, format="json")
    locked_resp = client.post("/api/v1/auth/login", {"phone": "+249912300001", "password": "OldPassword@2026"}, format="json")
    assert locked_resp.status_code == 429

    reset_resp = client.post(
        "/api/v1/auth/password-reset",
        {
            "identifier": "ahmed_sd",
            "national_id": "19980415231",
            "verification_method": "biometric",
            "new_password": "NewStrongPassword@2026!",
        },
        format="json",
    )
    assert reset_resp.status_code == 200
    assert reset_resp.json() == {"status": "ok", "message": "تم إعادة تعيين الرقم السري بنجاح"}

    # Verify Audit_Log recorded PASSWORD_RESET_COMPLETED
    assert Audit_Log.objects.filter(actor=u, action="PASSWORD_RESET_COMPLETED").exists()

    # Verify old password no longer works and new password logs in immediately (lockout cleared)
    old_login = client.post("/api/v1/auth/login", {"phone": "+249912300001", "password": "OldPassword@2026"}, format="json")
    assert old_login.status_code == 401

    new_login = client.post("/api/v1/auth/login", {"phone": "+249912300001", "password": "NewStrongPassword@2026!"}, format="json")
    assert new_login.status_code == 200
    assert "access" in new_login.data


# =============================================================================
# 13. التدقيق الشامل لعزل المستأجرين والمستخدمين (BOLA / IDOR / BOPLA / BFLA / Cache Isolation)
# =============================================================================
def test_13_comprehensive_tenant_and_user_isolation_audit(seeded_env):
    from core.crypto import uuid7

    client = APIClient()

    # 13.a) /api/v1/schema/ blocks unauthenticated (401/403) and non-admin/non-analyst roles (403)
    assert client.get("/api/v1/schema/").status_code in (401, 403)

    u1 = User.objects.create_user(phone="+249912300101", password="JobSeeker1@2026", role="jobseeker", is_verified=True)
    js1 = JobSeeker.objects.create(user=u1, full_name="باحث أول")
    Consent.objects.create(user=u1, purpose="matching")

    u2 = User.objects.create_user(phone="+249912300102", password="JobSeeker2@2026", role="jobseeker", is_verified=True)
    js2 = JobSeeker.objects.create(user=u2, full_name="باحث ثانٍ")
    Consent.objects.create(user=u2, purpose="matching")

    t_js1 = client.post("/api/v1/auth/login", {"phone": "+249912300101", "password": "JobSeeker1@2026"}, format="json").data["access"]
    t_js2 = client.post("/api/v1/auth/login", {"phone": "+249912300102", "password": "JobSeeker2@2026"}, format="json").data["access"]
    t_emp_a = client.post("/api/v1/auth/login", {"phone": "+249910000004", "password": "Employer@2026"}, format="json").data["access"]
    t_tr_a = client.post("/api/v1/auth/login", {"phone": "+249910000005", "password": "Trainer@2026"}, format="json").data["access"]
    t_analyst = client.post("/api/v1/auth/login", {"phone": "+249910000002", "password": "Analyst@2026"}, format="json").data["access"]

    client.credentials(HTTP_AUTHORIZATION=f"Bearer {t_js1}")
    assert client.get("/api/v1/schema/").status_code == 403

    # 13.b) Self-registration blocks privileged roles (admin, analyst, attestor)
    for priv_role in ("admin", "analyst", "attestor"):
        r_priv = client.post(
            "/api/v1/auth/register",
            {"phone": f"+2499199900{priv_role[:2]}", "password": "PrivUser@2026!", "role": priv_role},
            format="json",
        )
        assert r_priv.status_code == 400

    # 13.c) BOPLA / Mass-Assignment blocked on PATCH /api/v1/me/profile
    for bopla_payload in ({"role": "admin"}, {"is_verified": True}, {"is_approved": True}, {"phone": "+249910000001"}):
        assert client.patch("/api/v1/me/profile", bopla_payload, format="json").status_code == 403

    # 13.d) Draft vacancy isolation: Employer A creates a draft vacancy -> invisible to JobSeeker on list, gap, and training recs
    draft_vac = JobVacancy.objects.create(
        employer=seeded_env["employer"],
        title="وظيفة سرية قيد الإعداد (مسودة)",
        region="الخرطوم",
        sector="الكهرباء والطاقة",
        status="draft",
    )
    JobVacancy_Skill.objects.create(
        vacancy=draft_vac, skill=seeded_env["skills"]["elec"], required_level=4, weight=Decimal("1.00"), is_mandatory=True
    )
    js_vacs_draft_probe = client.get("/api/v1/vacancies?status=draft").data["results"]
    assert all(v["id"] != str(draft_vac.id) for v in js_vacs_draft_probe)
    assert client.get(f"/api/v1/me/gap?vacancy={draft_vac.id}").status_code == 404
    assert client.get(f"/api/v1/me/recommendations/training?vacancy={draft_vac.id}").status_code == 404

    # 13.e) Certificate tenant isolation: Trainer A issues cert to js1; Trainer B & js2 cannot see it in GET /api/v1/certificates
    client.credentials(HTTP_AUTHORIZATION=f"Bearer {t_tr_a}")
    cert_res = client.post(
        "/api/v1/certificates",
        {"jobseeker_id": str(js1.id), "skill_id": str(seeded_env["skills"]["elec"].id), "level": 4},
        format="json",
    )
    assert cert_res.status_code == 201
    assert len(client.get("/api/v1/certificates").data["results"]) == 1

    tc_b_user = User.objects.create_user(phone="+249910000115", password="TrainerB@2026", role="trainer", is_verified=True)
    TrainingCenter.objects.create(user=tc_b_user, name="مركز التدريب الثاني", region="كسلا", accreditation_no="KSL-009", is_approved=True)
    t_tr_b = client.post("/api/v1/auth/login", {"phone": "+249910000115", "password": "TrainerB@2026"}, format="json").data["access"]

    client.credentials(HTTP_AUTHORIZATION=f"Bearer {t_tr_b}")
    assert len(client.get("/api/v1/certificates").data["results"]) == 0
    # Trainer B cannot spoof Trainer A's center_id when issuing a certificate or program
    assert (
        client.post(
            "/api/v1/certificates",
            {
                "jobseeker_id": str(js1.id),
                "skill_id": str(seeded_env["skills"]["elec"].id),
                "center_id": str(seeded_env["program"].center_id),
            },
            format="json",
        ).status_code
        == 403
    )

    client.credentials(HTTP_AUTHORIZATION=f"Bearer {t_js2}")
    assert len(client.get("/api/v1/certificates").data["results"]) == 0

    client.credentials(HTTP_AUTHORIZATION=f"Bearer {t_emp_a}")
    assert client.get("/api/v1/certificates").status_code == 403
    assert client.get("/api/v1/me/contact-requests").status_code == 403

    # 13.f) Attestor isolation: Attestor B cannot view or decide Attestor A's assigned attestation
    att_a = User.objects.create_user(phone="+249910000103", password="AttestorA@2026", role="attestor", is_verified=True)
    att_b = User.objects.create_user(phone="+249910000203", password="AttestorB@2026", role="attestor", is_verified=True)
    t_att_b = client.post("/api/v1/auth/login", {"phone": "+249910000203", "password": "AttestorB@2026"}, format="json").data["access"]

    client.credentials(HTTP_AUTHORIZATION=f"Bearer {t_js1}")
    att_req = client.post(
        "/api/v1/attestations",
        {"kind": "skill", "attestor_id": str(att_a.id), "skill_id": str(seeded_env["skills"]["elec"].id), "skill_level": 4},
        format="json",
    )
    assert att_req.status_code == 201
    att_id = att_req.data["id"]

    client.credentials(HTTP_AUTHORIZATION=f"Bearer {t_att_b}")
    assert len(client.get("/api/v1/attestations").data["results"]) == 0
    assert client.patch(f"/api/v1/attestations/{att_id}/decide", {"status": "approved"}, format="json").status_code == 403

    # 13.g) Offline Sync cross-user client_op_id probe blocked
    op_js1 = str(uuid7())
    client.credentials(HTTP_AUTHORIZATION=f"Bearer {t_js1}")
    s1 = client.post(
        "/api/v1/sync/push",
        {"operations": [{"client_op_id": op_js1, "op_type": "update_profile", "payload": {"bio": "نبذة خاصة"}}]},
        format="json",
    )
    assert s1.status_code == 200
    assert s1.data["results"][0]["status"] == "applied"

    client.credentials(HTTP_AUTHORIZATION=f"Bearer {t_js2}")
    s2 = client.post(
        "/api/v1/sync/push",
        {"operations": [{"client_op_id": op_js1, "op_type": "update_profile", "payload": {"bio": "محاولة كشف"}}]},
        format="json",
    )
    assert s2.status_code == 200
    assert s2.data["results"][0]["status"] == "forbidden_cross_user_op"
    assert "result" not in s2.data["results"][0]

    # 13.h) Matching consent withdrawal immediately hides candidate from Employer candidate list
    client.credentials(HTTP_AUTHORIZATION=f"Bearer {t_emp_a}")
    cands_before = client.get(f"/api/v1/vacancies/{seeded_env['vacancy'].id}/candidates").data["candidates"]
    assert len(cands_before) == 2

    client.credentials(HTTP_AUTHORIZATION=f"Bearer {t_js1}")
    revoke_res = client.put("/api/v1/me/consents", {"purpose": "matching", "granted": False}, format="json")
    assert revoke_res.status_code == 200

    client.credentials(HTTP_AUTHORIZATION=f"Bearer {t_emp_a}")
    cands_after = client.get(f"/api/v1/vacancies/{seeded_env['vacancy'].id}/candidates").data["candidates"]
    assert len(cands_after) == 1

    # 13.i) Government Analyst cannot disable k-anonymity cell suppression via ?enforce_k10=false
    client.credentials(HTTP_AUTHORIZATION=f"Bearer {t_analyst}")
    gaps_k10 = client.get("/api/v1/analytics/gaps?enforce_k10=false").data
    assert gaps_k10["by_sector"][0]["cell_suppressed_k10"] is True
    assert gaps_k10["by_sector"][0]["registered_candidates"] is None


@pytest.mark.django_db
def test_14_owasp_top_10_comprehensive_security_controls(seeded_env):
    """
    14. المراجعة الأمنية الشاملة وفق معايير OWASP Top 10 (2021/2023):
    - A01/A07: منع الاستيلاء على الحسابات عبر تزوير كود SudaPass Callback وإلزام استخدام الكود لمرة واحدة فقط.
    - A07/API2: التحقق الصارم من نوع التوكن وبصمة كلمة المرور (pwd_fp) وإبطال الجلسة فور تسجيل الخروج أو تغيير كلمة المرور دون مسح JTI الآخرين.
    - A03: توسيع جدار الحماية (WAF) لحظر حقن النماذج (Form POST) و SSTI وحقن الأوامر وعبور المسارات.
    - A05: تقييد CORS و ALLOWED_HOSTS والتحقق من وجود ترويسات CSP و Permissions-Policy و X-Frame-Options: DENY.
    - A04/API4: تفعيل تحديد المعدل (Rate Limiting) بحد أقصى مع استجابة HTTP 429 وترويسة Retry-After.
    - A02: خلو docker-compose.yml من كلمات المرور الثابتة وتشديد nginx.conf.
    """
    client = APIClient()

    # 14.a) SudaPass forged code attack blocked (403); legitimate code works ONCE then replay returns 403
    admin_user = User.objects.create_user(
        phone="+249919999001", password="AdminPass@2026", role="admin", is_verified=True
    )
    forged_res = client.get("/api/v1/auth/sudapass/callback?phone=+249919999001&code=FORGED-CODE")
    assert forged_res.status_code == 403
    assert forged_res.data["code"] == "INVALID_SUDAPASS_CODE"

    reg_sp = client.post(
        "/api/v1/auth/register",
        {
            "phone": "+249919999002",
            "password": "SudaPassUser@2026",
            "role": "jobseeker",
            "full_name": "مستخدم سوداباس آمن",
            "verification_channel": "sudapass",
            "sudapass_available": True,
        },
        format="json",
    )
    assert reg_sp.status_code == 201
    issued_code = reg_sp.data["sudapass_code"]

    ok_cb = client.get(f"/api/v1/auth/sudapass/callback?phone=+249919999002&code={issued_code}")
    assert ok_cb.status_code == 200
    assert "access" in ok_cb.data

    replay_cb = client.get(f"/api/v1/auth/sudapass/callback?phone=+249919999002&code={issued_code}")
    assert replay_cb.status_code == 403

    # 14.b) Refresh token rejected as Access Bearer; Logout revokes both Access & Refresh JTIs
    login_a = client.post(
        "/api/v1/auth/login",
        {"phone": "+249919999001", "password": "AdminPass@2026"},
        format="json",
    ).data
    client.credentials(HTTP_AUTHORIZATION=f"Bearer {login_a['refresh']}")
    assert client.get("/api/v1/me/profile").status_code == 401

    client.credentials(HTTP_AUTHORIZATION=f"Bearer {login_a['access']}")
    assert client.get("/api/v1/me/profile").status_code == 200
    logout_res = client.post("/api/v1/auth/logout", {"refresh": login_a["refresh"]}, format="json")
    assert logout_res.status_code == 200
    assert client.get("/api/v1/me/profile").status_code == 401
    assert client.post("/api/v1/auth/token/refresh", {"refresh": login_a["refresh"]}, format="json").status_code == 401

    # 14.c) Password reset invalidates caller's old tokens WITHOUT wiping admin's revoked JTI (no cache.clear())
    client.credentials()
    js_user = User.objects.create_user(
        phone="+249919999003",
        password="OldUser@2026",
        role="jobseeker",
        is_verified=True,
        national_id_verified="SDN-999003",
    )
    JobSeeker.objects.create(user=js_user, full_name="سارة محمد")
    login_js = client.post(
        "/api/v1/auth/login",
        {"phone": "+249919999003", "password": "OldUser@2026"},
        format="json",
    ).data

    reset_res = client.post(
        "/api/v1/auth/password-reset",
        {
            "identifier": "+249919999003",
            "national_id": "SDN-999003",
            "verification_method": "biometric",
            "new_password": "NewUser@2026",
        },
        format="json",
    )
    assert reset_res.status_code == 200
    client.credentials(HTTP_AUTHORIZATION=f"Bearer {login_js['access']}")
    assert client.get("/api/v1/me/profile").status_code == 401
    assert client.post("/api/v1/auth/token/refresh", {"refresh": login_js["refresh"]}, format="json").status_code == 401
    client.credentials(HTTP_AUTHORIZATION=f"Bearer {login_a['access']}")
    assert client.get("/api/v1/me/profile").status_code == 401

    # 14.d) Expanded WAF blocks SSTI, Command Injection, Form POST XSS, and Path Traversal
    client.credentials()
    ssti_res = client.post("/api/v1/me/profile", {"bio": "{{7*7}}"}, format="json")
    assert ssti_res.status_code == 400
    assert ssti_res.json()["code"] == "WAF_INJECTION_BLOCKED"

    cmd_res = client.post("/api/v1/me/profile", {"bio": "; cat /etc/passwd"}, format="json")
    assert cmd_res.status_code == 400
    assert cmd_res.json()["code"] == "WAF_INJECTION_BLOCKED"

    form_xss = client.post("/api/v1/me/profile", {"bio": "<script>alert(1)</script>"})
    assert form_xss.status_code == 400
    assert form_xss.json()["code"] == "WAF_XSS_BLOCKED"

    trav_res = client.get("/api/v1/jobs/..%2f..%2fetc/passwd")
    assert trav_res.status_code == 400
    assert trav_res.json()["code"] == "WAF_INJECTION_BLOCKED"

    # 14.e) Strict CORS & OWASP Security Headers (CSP, Permissions-Policy, X-Frame-Options: DENY)
    assert settings.CORS_ALLOW_ALL_ORIGINS is False
    assert "*" not in settings.ALLOWED_HOSTS
    cors_res = client.get("/api/v1/health", HTTP_ORIGIN="https://evil-attacker.example")
    assert cors_res.status_code == 200
    assert cors_res.get("Access-Control-Allow-Origin") != "https://evil-attacker.example"
    assert cors_res.get("Access-Control-Allow-Origin") != "*"
    assert "Content-Security-Policy" in cors_res
    assert "Permissions-Policy" in cors_res
    assert cors_res["X-Frame-Options"] == "DENY"
    assert cors_res["X-Content-Type-Options"] == "nosniff"

    # 14.f) Application-Layer Rate Limiting on sensitive password-reset endpoint (5 per 5m -> 6th returns 429)
    reset_rate_limits()
    for i in range(5):
        r = client.post(
            "/api/v1/auth/password-reset",
            {
                "identifier": "+249919999003",
                "national_id": "WRONG-ID",
                "verification_method": "otp",
                "new_password": "NewUser@2026",
            },
            format="json",
        )
        assert r.status_code in (400, 404)
    blocked = client.post(
        "/api/v1/auth/password-reset",
        {
            "identifier": "+249919999003",
            "national_id": "WRONG-ID",
            "verification_method": "otp",
            "new_password": "NewUser@2026",
        },
        format="json",
    )
    assert blocked.status_code == 429
    assert "Retry-After" in blocked

    # 14.g) Docker Compose & Nginx config security hygiene
    docker_text = (PROJECT_ROOT / "docker-compose.yml").read_text(encoding="utf-8")
    assert "nsp_secure_password_2026" not in docker_text
    assert "POSTGRES_PASSWORD:-" in docker_text
    nginx_text = (PROJECT_ROOT / "nginx" / "nginx.conf").read_text(encoding="utf-8")
    assert 'X-Frame-Options "DENY"' in nginx_text
    assert "password-reset|token|sudapass" in nginx_text

