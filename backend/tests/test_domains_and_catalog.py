"""
Comprehensive tests for Sudanese Universities & 10 Specializations Domain Upgrade:
- GET /api/v1/catalog/
- GET /api/v1/search/?q=<query>&lang=<ar|en>
- POST /api/v1/auth/register/, GET /api/v1/auth/me/, PATCH/PUT /api/v1/auth/profile/
- GET /api/v1/assessments/?specialization=<code>&all=<0|1> (CS vs Electrical isolation, no correct_option leak, server-side bilingual grading)
- GET /api/v1/skills/?specialization=<code>, GET /api/v1/jobs/?specialization=<code>, GET /api/v1/training/courses/?specialization=<code>, GET /api/v1/matching/gap/
- DELETE endpoints for ConfirmDeleteModal (/api/v1/me/skills/<id>, /api/v1/jobs/<id>, /api/v1/training/courses/<id>)
- All 10 specializations seeded completely via `seed_initial_data`
"""
from decimal import Decimal
import pytest
from django.core.cache import cache
from django.core.management import call_command
from rest_framework.test import APIClient

from accounts.authentication import generate_jwt_pair
from accounts.models import Employer, JobSeeker, TrainingCenter, User
from assessments.models import Assessment, JobSeeker_Skill, Skill
from core.catalog import SPECIALIZATIONS, SUDAN_UNIVERSITIES
from core.ratelimit import reset_rate_limits
from jobs.models import JobVacancy, JobVacancy_Skill
from training.models import TrainingProgram


@pytest.fixture(autouse=True)
def reset_state():
    cache.clear()
    reset_rate_limits()


@pytest.fixture
def domain_seeded_db(db):
    call_command("seed_initial_data")
    return True


@pytest.mark.django_db
def test_catalog_endpoint_covers_sudan_universities_and_10_specializations(domain_seeded_db):
    client = APIClient()
    res = client.get("/api/v1/catalog/")
    assert res.status_code == 200
    data = res.json()

    uni_ids = {u["id"] for u in data["universities"]}
    for required_id in (
        "uofk",
        "sust",
        "oiu",
        "neelain",
        "gezira",
        "red_sea",
        "kassala",
        "bahri",
        "karary",
        "technical_colleges",
        "vocational_other",
    ):
        assert required_id in uni_ids

    specs = data["specializations"]
    assert len(specs) == 10
    expected_codes = {
        "computer_science",
        "electrical_engineering",
        "mechanical_engineering",
        "civil_engineering",
        "accounting_finance",
        "business_admin",
        "nursing_health",
        "agriculture_food",
        "solar_renewable",
        "vocational_crafts",
    }
    assert {s["code"] for s in specs} == expected_codes
    for s in specs:
        assert s["name_ar"]
        assert s["name_en"]
        assert len(s["skills"]) >= 4
        for sk in s["skills"]:
            assert sk["id"] is not None
            assert sk["code"]
            assert sk["name_ar"]
            assert sk["name_en"]
            assert sk["category"]


@pytest.mark.django_db
def test_cs_vs_electrical_isolation_on_register_skills_and_assessments(domain_seeded_db):
    client = APIClient()

    # 1. Register a Computer Science student at University of Khartoum
    reg_cs = client.post(
        "/api/v1/auth/register/",
        {
            "phone": "+249915550001",
            "password": "CSStudent@2026!",
            "full_name": "محمد الأمين الحسن",
            "role": "jobseeker",
            "university": "uofk",
            "specialization": "computer_science",
            "verification_channel": "otp",
        },
        format="json",
    )
    assert reg_cs.status_code == 201
    assert reg_cs.data["university"] == "uofk"
    assert reg_cs.data["specialization"] == "computer_science"

    otp_cs = reg_cs.data["dev_otp_preview"]
    ver_cs = client.post("/api/v1/auth/otp/verify/", {"phone": "+249915550001", "code": otp_cs}, format="json")
    assert ver_cs.status_code == 200
    assert ver_cs.data["user"]["university"] == "uofk"
    assert ver_cs.data["user"]["specialization"] == "computer_science"

    client.credentials(HTTP_AUTHORIZATION=f"Bearer {ver_cs.data['access']}")

    # Verify /api/v1/auth/me/ returns university & specialization
    me_res = client.get("/api/v1/auth/me/")
    assert me_res.status_code == 200
    assert me_res.data["university"] == "uofk"
    assert me_res.data["specialization"] == "computer_science"
    assert me_res.data["jobseeker"]["university"] == "uofk"
    assert me_res.data["jobseeker"]["specialization"] == "computer_science"

    # Verify CS student received ONLY Computer Science starter skills — ZERO Electrical skills
    my_skills = client.get("/api/v1/me/skills/").json()["results"]
    assert len(my_skills) >= 2
    assert all(sk["specialization"] == "computer_science" for sk in my_skills)
    assert not any("كهربائ" in sk["skill_name_ar"] for sk in my_skills)

    # Verify /api/v1/skills/ defaults to CS skills for CS student
    cat_skills = client.get("/api/v1/skills/").json()["results"]
    assert len(cat_skills) >= 4
    assert all(sk["specialization"] == "computer_science" for sk in cat_skills)

    # Verify /api/v1/assessments/ returns ONLY CS assessments and ZERO Electrical assessments
    cs_assess = client.get("/api/v1/assessments/").json()["results"]
    assert len(cs_assess) >= 2
    assert all(a["specialization"] == "computer_science" for a in cs_assess)
    assert not any(a["specialization"] == "electrical_engineering" for a in cs_assess)
    assert "correct_option" not in str(cs_assess)

    # Start a CS assessment attempt and verify bilingual package & zero leaked correct_option
    target_assess = cs_assess[0]
    start_res = client.post(f"/api/v1/assessments/{target_assess['id']}/attempts/", {}, format="json")
    assert start_res.status_code == 201
    start_data = start_res.json()
    assert start_data["specialization"] == "computer_science"
    assert start_data["title_ar"]
    assert start_data["title_en"]
    assert "correct_option" not in str(start_data)
    q0 = start_data["package"]["questions"][0]
    assert q0["prompt_ar"]
    assert q0["prompt_en"]
    assert len(q0["options_ar"]) >= 3
    assert len(q0["options_en"]) >= 3

    # Grade strictly server-side using English option text / canonical key
    # In seeded CS practical assessment, cs_p1='b', cs_p2='a', cs_p3='b'
    answers = {q["id"]: "b" if idx != 1 else "a" for idx, q in enumerate(start_data["package"]["questions"])}
    submit_res = client.post(
        f"/api/v1/attempts/{start_data['attempt_id']}/submit/",
        {"answers": answers, "score": 1.0},
        format="json",
    )
    assert submit_res.status_code == 200
    assert submit_res.data["score"] == 100.0
    assert submit_res.data["passed"] is True

    # ?all=1 returns all 10 specializations' assessments
    all_assess = client.get("/api/v1/assessments/?all=1").json()["results"]
    assert {a["specialization"] for a in all_assess} == {s["code"] for s in SPECIALIZATIONS}

    # 2. Register an Electrical Engineering student at SUST
    client.credentials()
    reg_ee = client.post(
        "/api/v1/auth/register/",
        {
            "phone": "+249915550002",
            "password": "EEStudent@2026!",
            "full_name": "طارق عوض الكريم",
            "role": "jobseeker",
            "university": "sust",
            "specialization": "electrical_engineering",
            "verification_channel": "otp",
        },
        format="json",
    )
    assert reg_ee.status_code == 201
    ver_ee = client.post(
        "/api/v1/auth/otp/verify/",
        {"phone": "+249915550002", "code": reg_ee.data["dev_otp_preview"]},
        format="json",
    )
    client.credentials(HTTP_AUTHORIZATION=f"Bearer {ver_ee.data['access']}")

    ee_assess = client.get("/api/v1/assessments/").json()["results"]
    assert len(ee_assess) >= 2
    assert all(a["specialization"] == "electrical_engineering" for a in ee_assess)
    assert not any(a["specialization"] == "computer_science" for a in ee_assess)

    ee_skills = client.get("/api/v1/me/skills/").json()["results"]
    assert all(sk["specialization"] == "electrical_engineering" for sk in ee_skills)


@pytest.mark.django_db
def test_profile_update_validation_and_domain_filtering(domain_seeded_db):
    client = APIClient()
    u = User.objects.create_user(phone="+249915550003", password="ProfileUser@2026!", role="jobseeker", is_verified=True)
    JobSeeker.objects.create(user=u, full_name="نورة كمال", university="uofk", specialization="computer_science")
    token = generate_jwt_pair(u)["access"]
    client.credentials(HTTP_AUTHORIZATION=f"Bearer {token}")

    # Invalid specialization rejected with 400
    bad_patch = client.patch("/api/v1/auth/profile/", {"specialization": "astrology_invalid"}, format="json")
    assert bad_patch.status_code == 400

    # Valid PUT updates university & specialization
    ok_put = client.put(
        "/api/v1/auth/profile/",
        {"university": "gezira", "specialization": "nursing_health"},
        format="json",
    )
    assert ok_put.status_code == 200
    assert ok_put.data["university"] == "gezira"
    assert ok_put.data["specialization"] == "nursing_health"

    # Assessments, jobs, courses, and gap now reflect nursing_health
    assess_res = client.get("/api/v1/assessments/").json()["results"]
    assert len(assess_res) >= 2
    assert all(a["specialization"] == "nursing_health" for a in assess_res)

    jobs_res = client.get("/api/v1/jobs/?specialization=nursing_health").json()["results"]
    assert len(jobs_res) >= 1
    assert all(j["specialization"] == "nursing_health" for j in jobs_res)

    courses_res = client.get("/api/v1/training/courses/?specialization=nursing_health").json()["results"]
    assert len(courses_res) >= 2
    assert all(c["specialization"] == "nursing_health" for c in courses_res)

    gap_res = client.get("/api/v1/matching/gap/")
    assert gap_res.status_code == 200
    assert gap_res.data["specialization"] == "nursing_health"


@pytest.mark.django_db
def test_bilingual_live_search_endpoint(domain_seeded_db):
    client = APIClient()

    # English search: Python
    res_en = client.get("/api/v1/search/?q=Python&lang=en")
    assert res_en.status_code == 200
    data_en = res_en.json()
    assert len(data_en["skills"]) >= 1
    assert len(data_en["courses"]) >= 1
    assert len(data_en["jobs"]) >= 1

    # Arabic search: الأمن السيبراني
    res_ar = client.get("/api/v1/search/?q=الأمن السيبراني&lang=ar")
    assert res_ar.status_code == 200
    data_ar = res_ar.json()
    assert len(data_ar["skills"]) >= 1
    assert len(data_ar["courses"]) >= 1

    # Arabic search: كهرباء
    res_elec = client.get("/api/v1/search/?q=كهربائ&lang=ar")
    assert res_elec.status_code == 200
    assert len(res_elec.json()["skills"]) >= 1
    assert len(res_elec.json()["specializations"]) >= 1

    # University search: الخرطوم
    res_uni = client.get("/api/v1/search/?q=الخرطوم&lang=ar")
    assert res_uni.status_code == 200
    assert len(res_uni.json()["universities"]) >= 1


@pytest.mark.django_db
def test_delete_endpoints_for_confirm_delete_modal(domain_seeded_db):
    client = APIClient()

    # 1. JobSeeker deletes own skill via DELETE /api/v1/me/skills/<uuid:pk>/
    u = User.objects.create_user(phone="+249915550004", password="DelUser@2026!", role="jobseeker", is_verified=True)
    js = JobSeeker.objects.create(user=u, full_name="سامي عمر", specialization="computer_science")
    sk = Skill.objects.filter(specialization="computer_science").first()
    js_sk = JobSeeker_Skill.objects.create(jobseeker=js, skill=sk, level=3)

    client.credentials(HTTP_AUTHORIZATION=f"Bearer {generate_jwt_pair(u)['access']}")
    del_sk = client.delete(f"/api/v1/me/skills/{js_sk.id}/")
    assert del_sk.status_code == 200
    assert not JobSeeker_Skill.objects.filter(id=js_sk.id).exists()

    # 2. Employer deletes own job via DELETE /api/v1/jobs/<uuid:pk>/; other employer gets 403
    emp_user = User.objects.get(phone="+249910000004")
    emp = emp_user.employer_profile
    vac = JobVacancy.objects.create(
        employer=emp,
        title="وظيفة تجريبية للحذف",
        region="الخرطوم",
        sector="تقنية المعلومات",
        specialization="computer_science",
        status="open",
    )
    other_emp_u = User.objects.create_user(phone="+249915550005", password="OtherEmp@2026!", role="employer", is_verified=True)
    Employer.objects.create(user=other_emp_u, org_name="شركة أخرى", sector="تقنية", is_approved=True)

    client.credentials(HTTP_AUTHORIZATION=f"Bearer {generate_jwt_pair(other_emp_u)['access']}")
    assert client.delete(f"/api/v1/jobs/{vac.id}/").status_code == 403

    client.credentials(HTTP_AUTHORIZATION=f"Bearer {generate_jwt_pair(emp_user)['access']}")
    del_vac = client.delete(f"/api/v1/jobs/{vac.id}/")
    assert del_vac.status_code == 200
    assert not JobVacancy.objects.filter(id=vac.id).exists()

    # 3. Trainer deletes own course via DELETE /api/v1/training/courses/<uuid:pk>/
    tc_user = User.objects.get(phone="+249910000005")
    tc = tc_user.training_center_profile
    prog = TrainingProgram.objects.create(
        center=tc, title="دورة تجريبية للحذف", specialization="computer_science", mode="online", is_active=True
    )
    client.credentials(HTTP_AUTHORIZATION=f"Bearer {generate_jwt_pair(tc_user)['access']}")
    del_prog = client.delete(f"/api/v1/training/courses/{prog.id}/")
    assert del_prog.status_code == 200
    assert not TrainingProgram.objects.filter(id=prog.id).exists()


@pytest.mark.django_db
def test_seed_initial_data_preserves_existing_accounts(domain_seeded_db):
    u = User.objects.create_user(phone="+249915550099", password="KeepMe@2026!", role="jobseeker", is_verified=True)
    JobSeeker.objects.create(user=u, full_name="حساب حالي", university="karary", specialization="solar_renewable")

    call_command("seed_initial_data")
    u.refresh_from_db()
    assert u.check_password("KeepMe@2026!") is True
    assert u.jobseeker_profile.university == "karary"
    assert u.jobseeker_profile.specialization == "solar_renewable"


@pytest.mark.django_db
def test_i18n_and_domains_js_asset_served():
    client = APIClient()
    res = client.get("/i18n_and_domains.js")
    assert res.status_code == 200
    assert "application/javascript" in res["Content-Type"]

