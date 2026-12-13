-- =============================================================================
-- منصة ذكاء المهارات الوطنية (National Skills Intelligence Platform)
-- الفصل الخامس: التصميم المادي لقاعدة البيانات (PostgreSQL 16 - 22 Physical Tables + 1 MV)
-- المفاتيح الأساسية: UUIDv7 (RFC 9562) | التطبيع: الصيغة الطبيعية الثالثة (3NF)
-- =============================================================================

CREATE EXTENSION IF NOT EXISTS pg_trgm;

-- -----------------------------------------------------------------------------
-- المجموعة 1: جداول الهوية والملفات الشخصية (6 جداول - جدول 5.9)
-- -----------------------------------------------------------------------------

-- 1. جدول المستخدمين (User)
CREATE TABLE IF NOT EXISTS "User" (
    id UUID PRIMARY KEY,
    phone VARCHAR(25) NOT NULL UNIQUE,
    email VARCHAR(150) UNIQUE NULL,
    password_hash VARCHAR(255) NOT NULL DEFAULT '',
    role VARCHAR(20) NOT NULL DEFAULT 'jobseeker'
        CONSTRAINT chk_user_role_valid CHECK (role IN ('jobseeker','employer','trainer','attestor','analyst','admin')),
    is_verified BOOLEAN NOT NULL DEFAULT FALSE,
    verification_method VARCHAR(20) NOT NULL DEFAULT 'none'
        CONSTRAINT chk_user_verif_method CHECK (verification_method IN ('none','sudapass','otp','attestation')),
    national_id_verified VARCHAR(40) NULL,
    region VARCHAR(80) NOT NULL DEFAULT 'الخرطوم',
    is_active BOOLEAN NOT NULL DEFAULT TRUE,
    deletion_requested_at TIMESTAMPTZ NULL,
    created_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
);
CREATE INDEX IF NOT EXISTS idx_user_role ON "User" (role);

-- 2. جدول الباحثين عن عمل (JobSeeker) — تشفير AES-256 للحقول الحساسة
CREATE TABLE IF NOT EXISTS "JobSeeker" (
    id UUID PRIMARY KEY,
    user_id UUID NOT NULL UNIQUE REFERENCES "User"(id) ON DELETE CASCADE,
    full_name TEXT NOT NULL,            -- مشفر على مستوى الحقل AES-256-GCM
    birth_year TEXT NULL,               -- مشفر على مستوى الحقل AES-256-GCM
    gender VARCHAR(16) NOT NULL DEFAULT 'unspecified', -- لأغراض تدقيق العدالة فقط
    education_level VARCHAR(50) NOT NULL DEFAULT 'بكالوريوس',
    years_experience SMALLINT NOT NULL DEFAULT 0 CHECK (years_experience >= 0),
    is_displaced TEXT NOT NULL DEFAULT 'false', -- مشفر على مستوى الحقل AES-256-GCM
    electricity_access BOOLEAN NOT NULL DEFAULT TRUE,
    internet_access VARCHAR(25) NOT NULL DEFAULT 'intermittent'
        CONSTRAINT chk_js_internet_access CHECK (internet_access IN ('good','intermittent','offline_ussd')),
    languages JSONB NOT NULL DEFAULT '[]'::jsonb,
    bio TEXT NOT NULL DEFAULT '',
    university VARCHAR(160) NOT NULL DEFAULT '',
    specialization VARCHAR(60) NOT NULL DEFAULT 'computer_science'
);
CREATE INDEX IF NOT EXISTS idx_jobseeker_specialization ON "JobSeeker" (specialization);

-- 3. جدول أصحاب العمل (Employer)
CREATE TABLE IF NOT EXISTS "Employer" (
    id UUID PRIMARY KEY,
    user_id UUID NOT NULL UNIQUE REFERENCES "User"(id) ON DELETE CASCADE,
    org_name VARCHAR(160) NOT NULL,
    sector VARCHAR(80) NOT NULL,
    region VARCHAR(80) NOT NULL DEFAULT 'الخرطوم',
    size_band VARCHAR(20) NOT NULL DEFAULT 'medium'
        CONSTRAINT chk_employer_size CHECK (size_band IN ('small','medium','large')),
    is_approved BOOLEAN NOT NULL DEFAULT FALSE
);

-- 4. جدول مراكز التدريب المعتمدة (TrainingCenter)
CREATE TABLE IF NOT EXISTS "TrainingCenter" (
    id UUID PRIMARY KEY,
    user_id UUID NOT NULL UNIQUE REFERENCES "User"(id) ON DELETE CASCADE,
    name VARCHAR(160) NOT NULL,
    region VARCHAR(80) NOT NULL DEFAULT 'الخرطوم',
    accreditation_no VARCHAR(64) NOT NULL UNIQUE,
    is_approved BOOLEAN NOT NULL DEFAULT FALSE
);

-- 5. جدول رموز التحقق المؤقتة (OTP_Code)
CREATE TABLE IF NOT EXISTS "OTP_Code" (
    id UUID PRIMARY KEY,
    phone VARCHAR(25) NOT NULL,
    code_hash VARCHAR(255) NOT NULL,
    purpose VARCHAR(32) NOT NULL DEFAULT 'register',
    expires_at TIMESTAMPTZ NOT NULL,
    attempts SMALLINT NOT NULL DEFAULT 0 CHECK (attempts <= 5),
    consumed_at TIMESTAMPTZ NULL,
    created_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
);
CREATE INDEX IF NOT EXISTS idx_otp_phone ON "OTP_Code" (phone);

-- -----------------------------------------------------------------------------
-- المجموعة 2: جداول المهارات والتقييمات والتدريب (7 جداول - جدول 5.10)
-- -----------------------------------------------------------------------------

-- 7. جدول الكتالوج الوطني للمهارات (Skill)
CREATE TABLE IF NOT EXISTS "Skill" (
    id UUID PRIMARY KEY,
    code VARCHAR(80) NOT NULL DEFAULT '',
    name_ar VARCHAR(140) NOT NULL,
    name_en VARCHAR(140) NOT NULL DEFAULT '',
    category VARCHAR(80) NOT NULL,
    specialization VARCHAR(60) NOT NULL DEFAULT '',
    parent_id UUID NULL REFERENCES "Skill"(id) ON DELETE SET NULL,
    is_informal BOOLEAN NOT NULL DEFAULT FALSE,
    description TEXT NOT NULL DEFAULT ''
);
CREATE INDEX IF NOT EXISTS idx_skill_specialization ON "Skill" (specialization);
CREATE INDEX IF NOT EXISTS idx_skill_name_ar_trgm ON "Skill" USING GIN (name_ar gin_trgm_ops);

-- 6. جدول التزكيات المجتمعية والمهنية (Attestation)
CREATE TABLE IF NOT EXISTS "Attestation" (
    id UUID PRIMARY KEY,
    attestor_id UUID NOT NULL REFERENCES "User"(id) ON DELETE CASCADE,
    subject_id UUID NOT NULL REFERENCES "User"(id) ON DELETE CASCADE,
    kind VARCHAR(20) NOT NULL CONSTRAINT chk_attestation_kind CHECK (kind IN ('identity','skill')),
    skill_id UUID NULL REFERENCES "Skill"(id) ON DELETE SET NULL,
    skill_level SMALLINT NOT NULL DEFAULT 3 CHECK (skill_level BETWEEN 1 AND 5),
    evidence_note TEXT NOT NULL DEFAULT '',
    status VARCHAR(20) NOT NULL DEFAULT 'pending'
        CONSTRAINT chk_attestation_status CHECK (status IN ('pending','approved','rejected')),
    created_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    CONSTRAINT chk_no_self_attestation CHECK (attestor_id <> subject_id)
);

-- 8. جدول مهارات الباحث عن عمل (JobSeeker_Skill)
CREATE TABLE IF NOT EXISTS "JobSeeker_Skill" (
    id UUID PRIMARY KEY,
    jobseeker_id UUID NOT NULL REFERENCES "JobSeeker"(id) ON DELETE CASCADE,
    skill_id UUID NOT NULL REFERENCES "Skill"(id) ON DELETE CASCADE,
    level SMALLINT NOT NULL CHECK (level BETWEEN 1 AND 5),
    years SMALLINT NOT NULL DEFAULT 0 CHECK (years >= 0),
    source VARCHAR(20) NOT NULL DEFAULT 'self'
        CONSTRAINT chk_js_skill_source CHECK (source IN ('self','assessed','certified','attested')),
    verification_status VARCHAR(25) NOT NULL DEFAULT 'unverified',
    updated_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    CONSTRAINT uq_jobseeker_skill UNIQUE (jobseeker_id, skill_id)
);
CREATE INDEX IF NOT EXISTS idx_js_skill_level ON "JobSeeker_Skill" (skill_id, level);

-- 9. جدول بنك الاختبارات والتقييمات العملية (Assessment)
CREATE TABLE IF NOT EXISTS "Assessment" (
    id UUID PRIMARY KEY,
    skill_id UUID NOT NULL REFERENCES "Skill"(id) ON DELETE CASCADE,
    title VARCHAR(180) NOT NULL,
    title_ar VARCHAR(180) NOT NULL DEFAULT '',
    title_en VARCHAR(180) NOT NULL DEFAULT '',
    specialization VARCHAR(60) NOT NULL DEFAULT '',
    is_attestation BOOLEAN NOT NULL DEFAULT FALSE,
    type VARCHAR(20) NOT NULL DEFAULT 'practical'
        CONSTRAINT chk_assessment_type CHECK (type IN ('practical','quiz','project')),
    duration_min SMALLINT NOT NULL DEFAULT 15 CHECK (duration_min > 0),
    pass_mark NUMERIC(5,2) NOT NULL DEFAULT 60.00,
    content JSONB NOT NULL DEFAULT '{}'::jsonb,
    version SMALLINT NOT NULL DEFAULT 1,
    is_published BOOLEAN NOT NULL DEFAULT TRUE
);

-- 10. جدول محاولات التقييم العملي للباحث (JobSeeker_Assessment)
CREATE TABLE IF NOT EXISTS "JobSeeker_Assessment" (
    id UUID PRIMARY KEY,
    jobseeker_id UUID NOT NULL REFERENCES "JobSeeker"(id) ON DELETE CASCADE,
    assessment_id UUID NOT NULL REFERENCES "Assessment"(id) ON DELETE CASCADE,
    attempt_number SMALLINT NOT NULL DEFAULT 1 CHECK (attempt_number >= 1),
    score NUMERIC(5,2) NOT NULL DEFAULT 0.00 CHECK (score BETWEEN 0 AND 100),
    status VARCHAR(20) NOT NULL DEFAULT 'started'
        CONSTRAINT chk_js_assess_status CHECK (status IN ('started','submitted','graded','expired')),
    answers JSONB NOT NULL DEFAULT '{}'::jsonb,
    started_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    submitted_at TIMESTAMPTZ NULL,
    graded_by VARCHAR(60) NOT NULL DEFAULT 'server_rubric_engine',
    CONSTRAINT uq_js_assessment_attempt UNIQUE (jobseeker_id, assessment_id, attempt_number)
);
CREATE INDEX IF NOT EXISTS idx_js_assess_submitted ON "JobSeeker_Assessment" (jobseeker_id, submitted_at DESC);

-- 11. جدول البرامج التدريبية (TrainingProgram)
CREATE TABLE IF NOT EXISTS "TrainingProgram" (
    id UUID PRIMARY KEY,
    center_id UUID NOT NULL REFERENCES "TrainingCenter"(id) ON DELETE CASCADE,
    title VARCHAR(180) NOT NULL,
    title_en VARCHAR(180) NOT NULL DEFAULT '',
    specialization VARCHAR(60) NOT NULL DEFAULT '',
    duration_weeks SMALLINT NOT NULL DEFAULT 2,
    duration_hours SMALLINT NOT NULL DEFAULT 12,
    mode VARCHAR(16) NOT NULL DEFAULT 'onsite'
        CONSTRAINT chk_program_mode CHECK (mode IN ('onsite','online','hybrid')),
    region VARCHAR(80) NOT NULL DEFAULT 'الخرطوم',
    cost_band VARCHAR(40) NOT NULL DEFAULT 'مجاني مدعوم',
    is_active BOOLEAN NOT NULL DEFAULT TRUE
);

-- 12. جدول مهارات البرنامج التدريبي (TrainingProgram_Skill)
CREATE TABLE IF NOT EXISTS "TrainingProgram_Skill" (
    id UUID PRIMARY KEY,
    program_id UUID NOT NULL REFERENCES "TrainingProgram"(id) ON DELETE CASCADE,
    skill_id UUID NOT NULL REFERENCES "Skill"(id) ON DELETE CASCADE,
    level_gained SMALLINT NOT NULL CHECK (level_gained BETWEEN 1 AND 5),
    CONSTRAINT uq_program_skill UNIQUE (program_id, skill_id)
);

-- 13. جدول الشهادات الرقمية وشارات المهارة (Certificate)
CREATE TABLE IF NOT EXISTS "Certificate" (
    id UUID PRIMARY KEY,
    jobseeker_id UUID NOT NULL REFERENCES "JobSeeker"(id) ON DELETE CASCADE,
    skill_id UUID NOT NULL REFERENCES "Skill"(id) ON DELETE CASCADE,
    issuer_id UUID NULL REFERENCES "TrainingCenter"(id) ON DELETE SET NULL,
    level SMALLINT NOT NULL DEFAULT 3 CHECK (level BETWEEN 1 AND 5),
    code VARCHAR(32) NOT NULL UNIQUE,
    issued_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    revoked_at TIMESTAMPTZ NULL
);
CREATE INDEX IF NOT EXISTS idx_certificate_jobseeker ON "Certificate" (jobseeker_id);

-- -----------------------------------------------------------------------------
-- المجموعة 3: جداول الوظائف والمطابقة والعمليات المساندة (9 جداول - جدول 5.11)
-- -----------------------------------------------------------------------------

-- 14. جدول الشواغر الوظيفية (JobVacancy)
CREATE TABLE IF NOT EXISTS "JobVacancy" (
    id UUID PRIMARY KEY,
    employer_id UUID NOT NULL REFERENCES "Employer"(id) ON DELETE CASCADE,
    title VARCHAR(180) NOT NULL,
    title_en VARCHAR(180) NOT NULL DEFAULT '',
    description TEXT NOT NULL DEFAULT '',
    description_en TEXT NOT NULL DEFAULT '',
    region VARCHAR(80) NOT NULL DEFAULT 'الخرطوم',
    sector VARCHAR(80) NOT NULL,
    specialization VARCHAR(60) NOT NULL DEFAULT '',
    status VARCHAR(16) NOT NULL DEFAULT 'open'
        CONSTRAINT chk_vacancy_status CHECK (status IN ('draft','open','closed')),
    published_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    expires_at TIMESTAMPTZ NULL
);
CREATE INDEX IF NOT EXISTS idx_vacancy_status_reg_sec ON "JobVacancy" (status, region, sector);

-- 15. جدول المهارات المطلوبة للشاغر وأوزانها (JobVacancy_Skill)
CREATE TABLE IF NOT EXISTS "JobVacancy_Skill" (
    id UUID PRIMARY KEY,
    vacancy_id UUID NOT NULL REFERENCES "JobVacancy"(id) ON DELETE CASCADE,
    skill_id UUID NOT NULL REFERENCES "Skill"(id) ON DELETE CASCADE,
    required_level SMALLINT NOT NULL CHECK (required_level BETWEEN 1 AND 5),
    weight NUMERIC(4,2) NOT NULL CHECK (weight > 0 AND weight <= 1),
    is_mandatory BOOLEAN NOT NULL DEFAULT FALSE,
    CONSTRAINT uq_vacancy_skill UNIQUE (vacancy_id, skill_id)
);

-- 16. جدول نتائج المطابقة والتوصيات والاعتراضات (Match_Result)
CREATE TABLE IF NOT EXISTS "Match_Result" (
    id UUID PRIMARY KEY,
    jobseeker_id UUID NOT NULL REFERENCES "JobSeeker"(id) ON DELETE CASCADE,
    vacancy_id UUID NOT NULL REFERENCES "JobVacancy"(id) ON DELETE CASCADE,
    score NUMERIC(5,4) NOT NULL CHECK (score BETWEEN 0 AND 1),
    confidence NUMERIC(5,4) NOT NULL CHECK (confidence BETWEEN 0 AND 1),
    explanation JSONB NOT NULL DEFAULT '{}'::jsonb,
    model_version VARCHAR(40) NOT NULL DEFAULT 'rule-calibrated-v1.0',
    appeal_status VARCHAR(16) NULL
        CONSTRAINT chk_match_appeal_status CHECK (appeal_status IS NULL OR appeal_status IN ('pending','upheld','overturned')),
    appeal_note TEXT NOT NULL DEFAULT '',
    appealed_at TIMESTAMPTZ NULL,
    created_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    CONSTRAINT uq_match_js_vacancy_model UNIQUE (jobseeker_id, vacancy_id, model_version)
);
CREATE INDEX IF NOT EXISTS idx_match_vacancy_score ON "Match_Result" (vacancy_id, score DESC);
CREATE INDEX IF NOT EXISTS idx_match_jobseeker ON "Match_Result" (jobseeker_id);

-- 17. جدول المعرّفات المجهّلة للفرز المقنّع وطلبات التواصل (CandidateAlias)
CREATE TABLE IF NOT EXISTS "CandidateAlias" (
    id UUID PRIMARY KEY,
    alias_code VARCHAR(24) NOT NULL UNIQUE,
    jobseeker_id UUID NOT NULL REFERENCES "JobSeeker"(id) ON DELETE CASCADE,
    vacancy_id UUID NOT NULL REFERENCES "JobVacancy"(id) ON DELETE CASCADE,
    interest_expressed BOOLEAN NOT NULL DEFAULT FALSE,
    contact_status VARCHAR(16) NOT NULL DEFAULT 'none'
        CONSTRAINT chk_alias_contact_status CHECK (contact_status IN ('none','requested','accepted','rejected')),
    requested_at TIMESTAMPTZ NULL,
    decided_at TIMESTAMPTZ NULL,
    revealed_at TIMESTAMPTZ NULL,
    created_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    CONSTRAINT uq_alias_jobseeker_vacancy UNIQUE (jobseeker_id, vacancy_id)
);

-- 18. جدول تدقيق العدالة الخوارزمية (FairnessAudit)
CREATE TABLE IF NOT EXISTS "FairnessAudit" (
    id UUID PRIMARY KEY,
    audit_period VARCHAR(24) NOT NULL,
    metric_name VARCHAR(32) NOT NULL,
    group_attribute VARCHAR(32) NOT NULL,
    group_value VARCHAR(64) NOT NULL,
    sample_size INTEGER NOT NULL DEFAULT 0,
    metric_value NUMERIC(6,4) NOT NULL,
    threshold NUMERIC(6,4) NOT NULL,
    status VARCHAR(20) NOT NULL
        CONSTRAINT chk_fairness_audit_status CHECK (status IN ('pass','warning','fail','human_review')),
    model_version VARCHAR(40) NOT NULL DEFAULT 'rule-calibrated-v1.0',
    reviewed_by UUID NULL REFERENCES "User"(id) ON DELETE SET NULL,
    review_note TEXT NOT NULL DEFAULT '',
    created_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
);
CREATE INDEX IF NOT EXISTS idx_fairness_period_metric_grp ON "FairnessAudit" (audit_period, metric_name, group_attribute);

-- 19. جدول الإشعارات النصية وداخل التطبيق (Notification)
CREATE TABLE IF NOT EXISTS "Notification" (
    id UUID PRIMARY KEY,
    user_id UUID NOT NULL REFERENCES "User"(id) ON DELETE CASCADE,
    channel VARCHAR(12) NOT NULL CONSTRAINT chk_notification_channel CHECK (channel IN ('sms','inapp')),
    template VARCHAR(64) NOT NULL DEFAULT 'general',
    payload JSONB NOT NULL DEFAULT '{}'::jsonb,
    status VARCHAR(12) NOT NULL DEFAULT 'sent'
        CONSTRAINT chk_notification_status CHECK (status IN ('queued','sent','failed')),
    sent_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

-- 20. جدول عمليات المزامنة للعمل دون اتصال (Sync_Operation)
CREATE TABLE IF NOT EXISTS "Sync_Operation" (
    id UUID PRIMARY KEY,
    client_op_id UUID NOT NULL UNIQUE,
    user_id UUID NOT NULL REFERENCES "User"(id) ON DELETE CASCADE,
    op_type VARCHAR(40) NOT NULL,
    payload JSONB NOT NULL DEFAULT '{}'::jsonb,
    result_summary JSONB NOT NULL DEFAULT '{}'::jsonb,
    status VARCHAR(20) NOT NULL
        CONSTRAINT chk_sync_op_status CHECK (status IN ('applied','conflict','rejected_stale')),
    client_ts TIMESTAMPTZ NOT NULL,
    applied_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

-- 21. جدول سجل التدقيق الإلحاقي غير القابل للتعديل (Audit_Log)
CREATE TABLE IF NOT EXISTS "Audit_Log" (
    id UUID PRIMARY KEY,
    actor_id UUID NULL REFERENCES "User"(id) ON DELETE SET NULL,
    action VARCHAR(80) NOT NULL,
    target_type VARCHAR(80) NOT NULL,
    target_id VARCHAR(64) NOT NULL DEFAULT '',
    ip_address INET NULL,
    details JSONB NOT NULL DEFAULT '{}'::jsonb,
    created_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
);
CREATE INDEX IF NOT EXISTS idx_audit_actor_created ON "Audit_Log" (actor_id, created_at);
CREATE INDEX IF NOT EXISTS idx_audit_created_brin ON "Audit_Log" USING BRIN (created_at);

-- 22. جدول موافقات المستخدم المستنيرة المنفصلة لكل غرض (Consent)
CREATE TABLE IF NOT EXISTS "Consent" (
    id UUID PRIMARY KEY,
    user_id UUID NOT NULL REFERENCES "User"(id) ON DELETE CASCADE,
    purpose VARCHAR(20) NOT NULL
        CONSTRAINT chk_consent_purpose CHECK (purpose IN ('matching','training','analytics')),
    granted_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    revoked_at TIMESTAMPTZ NULL
);

-- -----------------------------------------------------------------------------
-- العرض المادي المجدول (Materialized View): Gov_Dashboard (§5.7.2 & §5.8.5)
-- يحجب الخلايا الإحصائية الأقل من 10 أفراد (NFR-10)
-- -----------------------------------------------------------------------------
CREATE MATERIALIZED VIEW IF NOT EXISTS "Gov_Dashboard" AS
SELECT
    jv.region AS region,
    jv.sector AS sector,
    COUNT(DISTINCT js.id) AS total_jobseekers,
    COUNT(DISTINCT jv.id) AS open_vacancies,
    ROUND(AVG(1.0 - COALESCE(mr.score, 0.65))::numeric * 100, 2) AS avg_skill_gap_pct,
    NOW() AS refreshed_at
FROM "JobVacancy" jv
LEFT JOIN "Match_Result" mr ON mr.vacancy_id = jv.id
LEFT JOIN "JobSeeker" js ON js.id = mr.jobseeker_id
GROUP BY jv.region, jv.sector
HAVING COUNT(DISTINCT js.id) >= 10;

CREATE UNIQUE INDEX IF NOT EXISTS idx_gov_dashboard_reg_sec ON "Gov_Dashboard" (region, sector);
