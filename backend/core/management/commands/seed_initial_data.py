"""
Django Management Command: `python manage.py seed_initial_data`
Idempotently seeds the National Skills Catalog, Sudanese Employers, Training Programs,
and Open Vacancies so `docker-compose up --build` works out-of-the-box from zero.
"""
from decimal import Decimal
from django.core.management.base import BaseCommand
from accounts.models import Employer, JobSeeker, TrainingCenter, User
from assessments.models import Assessment, Skill
from jobs.models import JobVacancy, JobVacancy_Skill
from training.models import TrainingProgram, TrainingProgram_Skill


class Command(BaseCommand):
    help = "Idempotently seed National Skills Intelligence Platform (منصة ذكاء المهارات الوطنية) initial data."

    def handle(self, *args, **options):
        if Skill.objects.exists():
            self.stdout.write(self.style.SUCCESS("Initial data already present. Skipping seed."))
            return

        # 1. Seed National Skills Catalog
        s_elec = Skill.objects.create(
            name_ar="الصيانة الكهربائية",
            name_en="Electrical Maintenance",
            category="الكهرباء والطاقة",
            is_informal=True,
            description="صيانة لوحات التوزيع والدوائر الكهربائية الصناعية والمنزلية.",
        )
        s_blue = Skill.objects.create(
            name_ar="قراءة المخططات الفنية",
            name_en="Technical Blueprint Reading",
            category="الهندسة",
            is_informal=False,
            description="قراءة المخططات الهندسية والرموز القياسية IEC.",
        )
        s_safe = Skill.objects.create(
            name_ar="السلامة المهنية",
            name_en="Occupational Safety",
            category="السلامة",
            is_informal=False,
            description="تطبيق معايير السلامة المهنية وعزل مصادر الطاقة LOTO.",
        )
        s_solar = Skill.objects.create(
            name_ar="تركيب منظومات الطاقة الشمسية",
            name_en="Solar PV Installation",
            category="الكهرباء والطاقة",
            is_informal=True,
            description="تصميم وتركيب الألواح والإنفرترات الشمسية ومضخات الري.",
        )

        # 2. Seed Published Practical Assessment
        Assessment.objects.create(
            skill=s_elec,
            title="تقييم السلامة المهنية ولوحات التوزيع الكهربائية",
            type="practical",
            duration_min=15,
            pass_mark=Decimal("60.00"),
            is_published=True,
            content={
                "instructions": "أجب عن المهام العملية التالية بدقة.",
                "questions": [
                    {
                        "id": "1",
                        "prompt": "عند العمل على لوحة كهربائية، ما الخطوة الأولى الواجب اتخاذها قبل البدء؟",
                        "options": ["أ) ارتداء القفازات فقط", "ب) فصل التيار وتأكيد انعدام الجهد", "ج) الاستعانة بزميل"],
                        "correct_option": "ب) فصل التيار وتأكيد انعدام الجهد",
                        "weight": 1.0,
                    }
                ],
            },
        )

        # 3. Seed Admin, Analyst, Employer, Trainer, and Demo JobSeeker
        User.objects.create_superuser(phone="+249910000001", password="Admin@2026", region="الخرطوم")
        User.objects.create_user(
            phone="+249910000002", password="Analyst@2026", role="analyst", region="الخرطوم", is_verified=True
        )

        emp_user = User.objects.create_user(
            phone="+249910000004", password="Employer@2026", role="employer", region="الخرطوم", is_verified=True
        )
        emp = Employer.objects.create(
            user=emp_user,
            org_name="شركة الخدمات المتكاملة والإنشاءات",
            sector="الكهرباء والطاقة",
            region="الخرطوم",
            size_band="large",
            is_approved=True,
        )

        tc_user = User.objects.create_user(
            phone="+249910000005", password="Trainer@2026", role="trainer", region="الخرطوم", is_verified=True
        )
        tc = TrainingCenter.objects.create(
            user=tc_user,
            name="مركز التدريب المهني السوداني الكوري — الخرطوم (KOICA VTC)",
            region="الخرطوم",
            accreditation_no="NCTVTA-KOICA-01",
            is_approved=True,
        )

        # 4. Seed Open Vacancy with weights summing to 1.00
        vac = JobVacancy.objects.create(
            employer=emp,
            title="فني صيانة كهربائية ولوحات تحكم",
            description="صيانة اللوحات الكهربائية الصناعية وقراءة المخططات الهندسية.",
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

        # 5. Seed Active Training Program
        prog = TrainingProgram.objects.create(
            center=tc,
            title="دورة قراءة المخططات الكهربائية وصيانة اللوحات",
            mode="onsite",
            duration_weeks=2,
            duration_hours=30,
            region="الخرطوم",
            cost_band="مجاني مدعوم",
            is_active=True,
        )
        TrainingProgram_Skill.objects.create(program=prog, skill=s_blue, level_gained=3)
        TrainingProgram_Skill.objects.create(program=prog, skill=s_elec, level_gained=4)

        self.stdout.write(self.style.SUCCESS("Seeded National Skills Intelligence Platform (NSIS) successfully."))
