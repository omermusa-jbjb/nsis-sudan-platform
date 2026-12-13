"""
Shared idempotent seeding helpers for all 10 specializations, Sudanese universities,
skills, bilingual practical & attestation assessments, training courses, and job vacancies.
"""
from decimal import Decimal
from assessments.models import Assessment, Skill
from core.catalog import DOMAIN_ASSESSMENTS, DOMAIN_COURSES, DOMAIN_VACANCIES, SPECIALIZATIONS
from jobs.models import JobVacancy, JobVacancy_Skill
from training.models import TrainingProgram, TrainingProgram_Skill


def seed_all_domains(employer, center, skip_assessment_titles: set[str] | None = None) -> dict:
    """
    Idempotently seed skills, assessments, training programs, and vacancies across all 10 specializations.
    Never overwrites existing users or breaks existing accounts.
    """
    skip_titles = skip_assessment_titles or set()
    skills_by_code: dict[str, Skill] = {}

    # 1. Seed Skills across all 10 specializations
    for spec in SPECIALIZATIONS:
        spec_code = spec["code"]
        for sk in spec["skills"]:
            # Match by code first, or by existing name_ar so legacy skills get enriched cleanly
            skill_obj = Skill.objects.filter(code=sk["code"]).first() or Skill.objects.filter(name_ar=sk["name_ar"]).first()
            if skill_obj:
                skill_obj.code = sk["code"]
                skill_obj.name_ar = sk["name_ar"]
                skill_obj.name_en = sk["name_en"]
                skill_obj.category = sk["category"]
                skill_obj.specialization = spec_code
                skill_obj.is_informal = sk["is_informal"]
                skill_obj.description = sk["description"]
                skill_obj.save()
            else:
                skill_obj = Skill.objects.create(
                    code=sk["code"],
                    name_ar=sk["name_ar"],
                    name_en=sk["name_en"],
                    category=sk["category"],
                    specialization=spec_code,
                    is_informal=sk["is_informal"],
                    description=sk["description"],
                )
            skills_by_code[sk["code"]] = skill_obj

    # 2. Seed Bilingual Practical & Attestation Assessments across all 10 specializations
    for item in DOMAIN_ASSESSMENTS:
        if item["title_ar"] in skip_titles:
            continue
        sk_obj = skills_by_code.get(item["skill_code"])
        if not sk_obj:
            continue
        questions_payload = []
        for q in item["questions"]:
            questions_payload.append(
                {
                    "id": q["id"],
                    "type": q.get("type", "mcq"),
                    "weight": q.get("weight", 50),
                    "prompt": q["prompt_ar"],
                    "prompt_ar": q["prompt_ar"],
                    "prompt_en": q["prompt_en"],
                    "options": q["options_ar"],
                    "options_ar": q["options_ar"],
                    "options_en": q["options_en"],
                    "correct_option": q["correct_option"],
                    "explanation": q.get("explanation_ar", ""),
                    "explanation_ar": q.get("explanation_ar", ""),
                    "explanation_en": q.get("explanation_en", ""),
                }
            )
        content_payload = {
            "instructions": item["instructions_ar"],
            "instructions_ar": item["instructions_ar"],
            "instructions_en": item["instructions_en"],
            "questions": questions_payload,
        }
        existing_assess = Assessment.objects.filter(skill=sk_obj, title=item["title_ar"]).first()
        if existing_assess:
            existing_assess.title_ar = item["title_ar"]
            existing_assess.title_en = item["title_en"]
            existing_assess.specialization = item["specialization"]
            existing_assess.is_attestation = item["is_attestation"]
            existing_assess.type = item["type"]
            existing_assess.duration_min = item["duration_min"]
            existing_assess.pass_mark = Decimal(str(item["pass_mark"]))
            existing_assess.content = content_payload
            existing_assess.is_published = True
            existing_assess.save()
        else:
            Assessment.objects.create(
                skill=sk_obj,
                title=item["title_ar"],
                title_ar=item["title_ar"],
                title_en=item["title_en"],
                specialization=item["specialization"],
                is_attestation=item["is_attestation"],
                type=item["type"],
                duration_min=item["duration_min"],
                pass_mark=Decimal(str(item["pass_mark"])),
                version=1,
                is_published=True,
                content=content_payload,
            )

    # 3. Seed Bilingual Training Courses across all 10 specializations
    if center is not None:
        for spec_code, title_ar, title_en, sk_code, lvl, mode, reg, weeks in DOMAIN_COURSES:
            sk_obj = skills_by_code.get(sk_code)
            if not sk_obj:
                continue
            prog, _ = TrainingProgram.objects.update_or_create(
                center=center,
                title=title_ar,
                defaults={
                    "title_en": title_en,
                    "specialization": spec_code,
                    "duration_weeks": weeks,
                    "duration_hours": weeks * 6,
                    "mode": mode,
                    "region": reg,
                    "is_active": True,
                },
            )
            TrainingProgram_Skill.objects.update_or_create(
                program=prog,
                skill=sk_obj,
                defaults={"level_gained": lvl},
            )

    # 4. Seed Open Job Vacancies across all 10 specializations
    if employer is not None:
        for v_spec in DOMAIN_VACANCIES:
            vac, _ = JobVacancy.objects.update_or_create(
                employer=employer,
                title=v_spec["title_ar"],
                defaults={
                    "title_en": v_spec["title_en"],
                    "description": v_spec["description_ar"],
                    "description_en": v_spec["description_en"],
                    "region": v_spec["region"],
                    "sector": v_spec["sector"],
                    "specialization": v_spec["specialization"],
                    "status": "open",
                },
            )
            for sk_code, req_lvl, weight_str, is_mand in v_spec["skills"]:
                sk_obj = skills_by_code.get(sk_code)
                if sk_obj:
                    JobVacancy_Skill.objects.update_or_create(
                        vacancy=vac,
                        skill=sk_obj,
                        defaults={
                            "required_level": req_lvl,
                            "weight": Decimal(weight_str),
                            "is_mandatory": is_mand,
                        },
                    )

    return skills_by_code
