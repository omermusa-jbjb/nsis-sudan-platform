"""
Django Management Command: `python manage.py seed_initial_data`
Idempotently seeds the National Skills Catalog across all 10 specializations,
Sudanese Employers, Training Programs, Bilingual Assessments, and Open Vacancies
without breaking or overwriting existing accounts.
"""
from django.core.cache import cache
from django.core.management.base import BaseCommand
from accounts.models import Employer, TrainingCenter, User
from core.seeding import seed_all_domains


class Command(BaseCommand):
    help = "Idempotently seed National Skills Intelligence Platform (منصة ذكاء المهارات الوطنية) initial data."

    def handle(self, *args, **options):
        # 1. Idempotently ensure baseline system accounts exist (never overwrite existing passwords/profiles)
        if not User.objects.filter(phone="+249910000001").exists():
            User.objects.create_superuser(phone="+249910000001", password="Admin@2026", region="الخرطوم")

        if not User.objects.filter(phone="+249910000002").exists():
            User.objects.create_user(
                phone="+249910000002", password="Analyst@2026", role="analyst", region="الخرطوم", is_verified=True
            )

        if not User.objects.filter(phone="+249910000003").exists():
            User.objects.create_user(
                phone="+249910000003", password="Attestor@2026", role="attestor", region="كسلا", is_verified=True
            )

        emp_user = User.objects.filter(phone="+249910000004").first()
        if not emp_user:
            emp_user = User.objects.create_user(
                phone="+249910000004", password="Employer@2026", role="employer", region="الخرطوم", is_verified=True
            )
        emp = getattr(emp_user, "employer_profile", None)
        if not emp:
            emp = Employer.objects.create(
                user=emp_user,
                org_name="شركة الخدمات المتكاملة والإنشاءات",
                sector="الكهرباء والطاقة",
                region="الخرطوم",
                size_band="large",
                is_approved=True,
            )

        tc_user = User.objects.filter(phone="+249910000005").first()
        if not tc_user:
            tc_user = User.objects.create_user(
                phone="+249910000005", password="Trainer@2026", role="trainer", region="الخرطوم", is_verified=True
            )
        tc = getattr(tc_user, "training_center_profile", None)
        if not tc:
            tc = TrainingCenter.objects.create(
                user=tc_user,
                name="مركز التدريب المهني السوداني الكوري — الخرطوم (KOICA VTC)",
                region="الخرطوم",
                accreditation_no="NCTVTA-KOICA-01",
                is_approved=True,
            )

        # 2. Idempotently seed all 10 specializations, skills, assessments, courses, and vacancies
        skills_map = seed_all_domains(employer=emp, center=tc)
        cache.clear()
        self.stdout.write(
            self.style.SUCCESS(
                f"Seeded NSIS 10-Specialization Catalog successfully ({len(skills_map)} domain skills)."
            )
        )
