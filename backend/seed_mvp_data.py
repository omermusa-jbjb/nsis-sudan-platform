"""
Seed realistic Sudan labor-market MVP data covering all 22 physical tables (§5.8 & §5.14):
- 6 Roles: JobSeeker, Employer, TrainingCenter, Attestor, Analyst, Admin
- National Skills Catalog (Formal & Informal craft skills `is_informal=True`)
- 3 Practical/Quiz/Project Assessment tracks with Rubric scoring keys (FR-01)
- JobVacancy ("فني صيانة كهربائية") with exact Table 5.15 weights (0.50, 0.30, 0.20) & `is_mandatory`
- 5 Active Training Programs covering missing skills (FR-03)
- Digital Certificates with 12-char QR verification codes (FR-05)
- Community Attestations (FR-06), CandidateAliases (FR-07), FairnessAudit & Audit_Log (FR-11)
"""
from decimal import Decimal
import os
import sys
from pathlib import Path

os.environ.setdefault("OPENBLAS_NUM_THREADS", "1")
os.environ.setdefault("OMP_NUM_THREADS", "1")
os.environ.setdefault("MKL_NUM_THREADS", "1")

BASE_DIR = Path(__file__).resolve().parent
if str(BASE_DIR) not in sys.path:
    sys.path.insert(0, str(BASE_DIR))

os.environ.setdefault("DJANGO_SETTINGS_MODULE", "config.settings")
import django  # noqa: E402

django.setup()

from accounts.models import (  # noqa: E402
    Attestation,
    Consent,
    Employer,
    JobSeeker,
    TrainingCenter,
    User,
)
from analytics.views import run_in_memory_fairness_audit  # noqa: E402
from assessments.models import (  # noqa: E402
    Assessment,
    JobSeeker_Assessment,
    JobSeeker_Skill,
    Skill,
)
from core.seeding import seed_all_domains  # noqa: E402
from jobs.models import JobVacancy, JobVacancy_Skill  # noqa: E402
from jobs.views import _compute_all_matches_for_vacancy  # noqa: E402
from training.models import (  # noqa: E402
    Certificate,
    TrainingProgram,
    TrainingProgram_Skill,
)
from training.views import generate_certificate_code  # noqa: E402


def seed_all():
    # 1. Users across all 6 roles
    admin_user, _ = User.objects.update_or_create(
        phone="+249910000001",
        defaults={"role": "admin", "region": "الخرطوم", "is_verified": True, "verification_method": "sudapass", "is_staff": True, "is_superuser": True},
    )
    admin_user.set_password("Admin@2026")
    admin_user.save()

    analyst_user, _ = User.objects.update_or_create(
        phone="+249910000002",
        defaults={"role": "analyst", "region": "الخرطوم", "is_verified": True, "verification_method": "sudapass"},
    )
    analyst_user.set_password("Analyst@2026")
    analyst_user.save()

    attestor_user, _ = User.objects.update_or_create(
        phone="+249910000003",
        defaults={"role": "attestor", "region": "كسلا", "is_verified": True, "verification_method": "sudapass"},
    )
    attestor_user.set_password("Attestor@2026")
    attestor_user.save()

    emp_user, _ = User.objects.update_or_create(
        phone="+249910000004",
        defaults={"role": "employer", "region": "الخرطوم", "is_verified": True, "verification_method": "sudapass"},
    )
    emp_user.set_password("Employer@2026")
    emp_user.save()
    employer, _ = Employer.objects.update_or_create(
        user=emp_user,
        defaults={
            "org_name": "شركة الخدمات المتكاملة والإنشاءات",
            "sector": "الكهرباء والمياه",
            "region": "الخرطوم",
            "size_band": "large",
            "is_approved": True,
        },
    )

    tr_user, _ = User.objects.update_or_create(
        phone="+249910000005",
        defaults={"role": "trainer", "region": "الخرطوم", "is_verified": True, "verification_method": "sudapass"},
    )
    tr_user.set_password("Trainer@2026")
    tr_user.save()
    center, _ = TrainingCenter.objects.update_or_create(
        user=tr_user,
        defaults={
            "name": "مركز التدريب المهني المعتمد — الخرطوم",
            "region": "الخرطوم",
            "accreditation_no": "ACC-SD-104",
            "is_approved": True,
        },
    )

    # 2. National Skills Catalog (Formal & Informal craft skills)
    s_elec, _ = Skill.objects.update_or_create(
        name_ar="الصيانة الكهربائية",
        defaults={
            "code": "ee_maintenance",
            "name_en": "Electrical Maintenance",
            "category": "الكهرباء والمياه",
            "specialization": "electrical_engineering",
            "is_informal": True,
            "description": "تركيب وصيانة لوحات التوزيع والتمديدات الكهربائية",
        },
    )
    s_blueprint, _ = Skill.objects.update_or_create(
        name_ar="قراءة المخططات الفنية",
        defaults={
            "code": "ee_blueprints",
            "name_en": "Technical Blueprint Reading",
            "category": "الهندسة",
            "specialization": "electrical_engineering",
            "is_informal": False,
            "description": "قراءة المخططات الهندسية والدوائر الكهربائية",
        },
    )
    s_safety, _ = Skill.objects.update_or_create(
        name_ar="السلامة المهنية",
        defaults={
            "code": "ee_safety",
            "name_en": "Occupational Safety",
            "category": "السلامة",
            "specialization": "electrical_engineering",
            "is_informal": False,
            "description": "إجراءات العزل والسلامة في مواقع العمل",
        },
    )
    s_plumbing, _ = Skill.objects.update_or_create(
        name_ar="السباكة والتمديدات",
        defaults={
            "code": "vc_plumbing",
            "name_en": "Plumbing & Piping",
            "category": "البناء والتشييد",
            "specialization": "vocational_crafts",
            "is_informal": True,
            "description": "تمديد وصيانة شبكات المياه والصرف",
        },
    )
    s_welding, _ = Skill.objects.update_or_create(
        name_ar="اللحام وتشكيل المعادن",
        defaults={
            "code": "vc_welding",
            "name_en": "Welding & Metalwork",
            "category": "الصناعة والحرف",
            "specialization": "vocational_crafts",
            "is_informal": True,
            "description": "لحام الهياكل المعدنية والأنابيب",
        },
    )

    # 3. Three Assessment tracks (FR-01: practical, quiz, project) — kept first for DTM test ordering
    a_prac, _ = Assessment.objects.update_or_create(
        skill=s_elec,
        title="تقييم الأداء العملي: صيانة لوحات التوزيع وعزل الجهد",
        defaults={
            "title_ar": "تقييم الأداء العملي: صيانة لوحات التوزيع وعزل الجهد",
            "title_en": "Practical Assessment: Distribution Board Maintenance & LOTO Isolation",
            "specialization": "electrical_engineering",
            "is_attestation": False,
            "type": "practical",
            "duration_min": 15,
            "pass_mark": Decimal("60.00"),
            "version": 1,
            "is_published": True,
            "content": {
                "instructions": "أجب عن مواقف المحاكاة العملية التالية:",
                "instructions_ar": "أجب عن مواقف المحاكاة العملية التالية:",
                "instructions_en": "Answer the following practical electrical scenarios:",
                "questions": [
                    {
                        "id": "1",
                        "prompt": "عند العمل على لوحة كهربائية، ما الخطوة الأولى الواجب اتخاذها قبل البدء؟",
                        "prompt_ar": "عند العمل على لوحة كهربائية، ما الخطوة الأولى الواجب اتخاذها قبل البدء؟",
                        "prompt_en": "When working on an electrical panel, what is the first mandatory step?",
                        "options": ["a) ارتداء القفازات فقط", "b) فصل التيار وتأكيد انعدام الجهد", "c) الاستعانة بزميل"],
                        "options_ar": ["a) ارتداء القفازات فقط", "b) فصل التيار وتأكيد انعدام الجهد", "c) الاستعانة بزميل"],
                        "options_en": ["a) Wearing gloves only", "b) Isolate power and verify zero voltage", "c) Calling a colleague"],
                        "correct_option": "b",
                        "weight": 50,
                    },
                    {
                        "id": "2",
                        "prompt": "اشرح خطوات فحص العزل للوحة التوزيع",
                        "prompt_ar": "اشرح خطوات فحص العزل للوحة التوزيع",
                        "prompt_en": "Explain the insulation testing steps for a distribution board",
                        "rubric_keywords": ["فصل التيار", "جهاز الميغر"],
                        "weight": 50,
                    },
                ],
            },
        },
    )
    Assessment.objects.update_or_create(
        skill=s_blueprint,
        title="اختبار تطبيقي: قراءة المخططات والرموز الكهربائية",
        defaults={
            "title_ar": "اختبار تطبيقي: قراءة المخططات والرموز الكهربائية",
            "title_en": "Applied Quiz: Electrical Blueprints & Symbols",
            "specialization": "electrical_engineering",
            "is_attestation": True,
            "type": "quiz",
            "duration_min": 20,
            "pass_mark": Decimal("65.00"),
            "version": 1,
            "is_published": True,
            "content": {
                "questions": [
                    {"id": "1", "prompt": "ما الرمز القياسي لقاطع الدائرة الحراري؟", "options": ["a", "b", "c"], "correct_option": "a", "weight": 100}
                ]
            },
        },
    )
    Assessment.objects.update_or_create(
        skill=s_plumbing,
        title="مشروع ميداني: تمديد واختبار ضغط شبكة مياه",
        defaults={
            "title_ar": "مشروع ميداني: تمديد واختبار ضغط شبكة مياه",
            "title_en": "Field Project: Water Network Piping & Pressure Test",
            "specialization": "vocational_crafts",
            "is_attestation": False,
            "type": "project",
            "duration_min": 30,
            "pass_mark": Decimal("70.00"),
            "version": 1,
            "is_published": True,
            "content": {
                "questions": [
                    {"id": "1", "prompt": "اذكر خطوات اختبار الضغط وعدم التسريب", "rubric_keywords": ["مضخة الاختبار", "مراقبة المؤشر"], "weight": 100}
                ]
            },
        },
    )

    # 4. Five Active Training Programs (FR-03)
    programs_spec = [
        ("قراءة المخططات الكهربائية — مسار سريع", s_blueprint, 4, "onsite", "الخرطوم", 1),
        ("أساسيات اللوحات الكهربائية والتحكم", s_elec, 5, "onsite", "الخرطوم", 2),
        ("السلامة المهنية وعزل مصادر الطاقة (LOTO)", s_safety, 4, "online", "الخرطوم", 1),
        ("تمديدات السباكة الحديثة وشبكات المياه", s_plumbing, 4, "hybrid", "الجزيرة", 3),
        ("اللحام الصناعي المتقدم وتشكيل المعادن", s_welding, 4, "onsite", "كسلا", 4),
    ]
    for title, sk, lvl, mode, reg, weeks in programs_spec:
        prog, _ = TrainingProgram.objects.update_or_create(
            center=center,
            title=title,
            defaults={
                "specialization": sk.specialization,
                "duration_weeks": weeks,
                "duration_hours": weeks * 6,
                "mode": mode,
                "region": reg,
                "is_active": True,
            },
        )
        TrainingProgram_Skill.objects.update_or_create(
            program=prog, skill=sk, defaults={"level_gained": lvl}
        )

    # 5. Primary JobSeeker matching Table 5.15 ("أحمد محمد عثمان": S_elec=3, S_blueprint=1, S_safety=2)
    js_user1, _ = User.objects.update_or_create(
        phone="+249912300001",
        defaults={"role": "jobseeker", "region": "الخرطوم", "is_verified": True, "verification_method": "otp"},
    )
    js_user1.set_password("JobSeeker@2026")
    js_user1.save()
    js1, _ = JobSeeker.objects.update_or_create(
        user=js_user1,
        defaults={
            "full_name": "أحمد محمد عثمان",
            "birth_year": "1998",
            "gender": "male",
            "education_level": "دبلوم تقني",
            "years_experience": 3,
            "is_displaced": "true",
            "internet_access": "intermittent",
            "university": "sust",
            "specialization": "electrical_engineering",
        },
    )
    for p in ("matching", "training", "analytics"):
        Consent.objects.get_or_create(user=js_user1, purpose=p, revoked_at=None)

    JobSeeker_Skill.objects.update_or_create(
        jobseeker=js1, skill=s_elec, defaults={"level": 3, "years": 3, "source": "assessed", "verification_status": "assessed"}
    )
    JobSeeker_Skill.objects.update_or_create(
        jobseeker=js1, skill=s_blueprint, defaults={"level": 1, "years": 1, "source": "self", "verification_status": "unverified"}
    )
    JobSeeker_Skill.objects.update_or_create(
        jobseeker=js1, skill=s_safety, defaults={"level": 2, "years": 2, "source": "attested", "verification_status": "attested"}
    )

    JobSeeker_Assessment.objects.get_or_create(
        jobseeker=js1,
        assessment=a_prac,
        attempt_number=1,
        defaults={"score": Decimal("85.00"), "status": "graded", "answers": {"1": "b"}},
    )
    Attestation.objects.get_or_create(
        attestor=attestor_user,
        subject=js_user1,
        kind="skill",
        skill=s_safety,
        defaults={"skill_level": 2, "evidence_note": "تزكية ميدانية بمركز كسلا", "status": "approved"},
    )
    Certificate.objects.get_or_create(
        jobseeker=js1,
        skill=s_elec,
        defaults={"issuer": center, "level": 3, "code": generate_certificate_code()},
    )

    # Create additional diverse JobSeekers across regions & groups
    extra_candidates = [
        ("+249912300002", "فاطمة عبد الله آدم", "female", "كسلا", "true", 4, 4, 3, 3),
        ("+249912300003", "عمر الطيب دفع الله", "male", "الجزيرة", "false", 5, 4, 4, 2),
        ("+249912300004", "مريم حسن بابكر", "female", "الخرطوم", "false", 3, 3, 2, 2),
    ]
    for ph, name, gnd, reg, disp, exp, l1, l2, l3 in extra_candidates:
        u, _ = User.objects.update_or_create(
            phone=ph, defaults={"role": "jobseeker", "region": reg, "is_verified": True, "verification_method": "otp"}
        )
        js_x, _ = JobSeeker.objects.update_or_create(
            user=u,
            defaults={
                "full_name": name,
                "birth_year": "1997",
                "gender": gnd,
                "years_experience": exp,
                "is_displaced": disp,
                "university": "uofk",
                "specialization": "electrical_engineering",
            },
        )
        Consent.objects.get_or_create(user=u, purpose="matching", revoked_at=None)
        JobSeeker_Skill.objects.update_or_create(jobseeker=js_x, skill=s_elec, defaults={"level": l1, "source": "assessed", "verification_status": "assessed"})
        JobSeeker_Skill.objects.update_or_create(jobseeker=js_x, skill=s_blueprint, defaults={"level": l2, "source": "certified", "verification_status": "certified"})
        JobSeeker_Skill.objects.update_or_create(jobseeker=js_x, skill=s_safety, defaults={"level": l3, "source": "attested", "verification_status": "attested"})

    # 6. JobVacancy matching Table 5.15 ("فني صيانة كهربائية" with weights 0.50, 0.30, 0.20)
    vacancy, _ = JobVacancy.objects.update_or_create(
        employer=employer,
        title="فني صيانة كهربائية",
        defaults={
            "title_en": "Electrical Maintenance Technician",
            "description": "صيانة لوحات التوزيع وقراءة المخططات الكهربائية مع الالتزام بمعايير السلامة المهنية.",
            "description_en": "Maintain distribution boards, read electrical blueprints, and enforce occupational safety.",
            "region": "الخرطوم",
            "sector": "الكهرباء والمياه",
            "specialization": "electrical_engineering",
            "status": "open",
        },
    )
    JobVacancy_Skill.objects.update_or_create(
        vacancy=vacancy, skill=s_elec, defaults={"required_level": 4, "weight": Decimal("0.50"), "is_mandatory": True}
    )
    JobVacancy_Skill.objects.update_or_create(
        vacancy=vacancy, skill=s_blueprint, defaults={"required_level": 3, "weight": Decimal("0.30"), "is_mandatory": True}
    )
    JobVacancy_Skill.objects.update_or_create(
        vacancy=vacancy, skill=s_safety, defaults={"required_level": 2, "weight": Decimal("0.20"), "is_mandatory": False}
    )

    seed_all_domains(
        employer=employer,
        center=center,
        skip_assessment_titles={"تقييم الأداء العملي: صيانة لوحات التوزيع وعزل الجهد"},
    )
    _compute_all_matches_for_vacancy(vacancy)
    run_in_memory_fairness_audit(audit_period="2026-Q4")
    print("MVP seed completed successfully! Users:", User.objects.count(), "Skills:", Skill.objects.count())


if __name__ == "__main__":
    seed_all()
