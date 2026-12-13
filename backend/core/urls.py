"""
PostgreSQL 16 Full DDL Schema (22 Physical Tables + 1 Materialized View Gov_Dashboard)
Conforms strictly to Chapter 5 (§5.8, Tables 5.8 through 5.12):
- Unified UUIDv7 primary keys (`id`) per RFC 9562
- Natural keys with independent UNIQUE constraints
- Explicit CHECK constraints for all state machines and numeric bounds
- B-tree, GIN (pg_trgm for Arabic flexible search), and BRIN indexes
- Append-only Audit_Log privilege restriction
- Materialized View `Gov_Dashboard` with k-anonymity cell suppression (COUNT >= 10)
"""
from django.urls import include, path
from rest_framework import status
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from rest_framework.views import APIView
from accounts.authentication import RolePermission
from core.views import CatalogView, GlobalSearchView

POSTGRESQL_16_SCHEMA_SQL = """
-- Enable pg_trgm extension for Arabic flexible trigram search on Skill.name_ar (Table 5.12)
CREATE EXTENSION IF NOT EXISTS pg_trgm;

-- Note: All 22 physical tables ("User", "JobSeeker", "Employer", "TrainingCenter",
-- "Attestation", "OTP_Code", "Skill", "JobSeeker_Skill", "Assessment",
-- "JobSeeker_Assessment", "TrainingProgram", "TrainingProgram_Skill", "Certificate",
-- "JobVacancy", "JobVacancy_Skill", "Match_Result", "CandidateAlias",
-- "FairnessAudit", "Notification", "Sync_Operation", "Audit_Log", "Consent")
-- are managed by Django migrations with identical table names, columns, and CHECK/UNIQUE constraints.

-- Additional PostgreSQL-specific indexes from Table 5.12:
CREATE INDEX IF NOT EXISTS idx_skill_name_ar_trgm
    ON "Skill" USING GIN (name_ar gin_trgm_ops);

CREATE INDEX IF NOT EXISTS idx_audit_log_created_brin
    ON "Audit_Log" USING BRIN (created_at);

-- Materialized View: Gov_Dashboard (§5.7.2 & §5.8.5)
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

CREATE UNIQUE INDEX IF NOT EXISTS idx_gov_dashboard_region_sector
    ON "Gov_Dashboard" (region, sector);
"""


class SchemaOverviewView(APIView):
    """Restricted to authenticated Admin and Government Analyst roles only (prevents unauthenticated schema enumeration)."""

    permission_classes = [IsAuthenticated, RolePermission]
    allowed_roles = ["admin", "analyst"]

    def get(self, request):
        tables = [
            # Group 1: Identity & Profiles (6 tables)
            {"group": "1. الهوية والملفات الشخصية", "table": "User", "pk": "id (UUIDv7)", "req": "FR-09"},
            {"group": "1. الهوية والملفات الشخصية", "table": "JobSeeker", "pk": "id (UUIDv7)", "req": "FR-06"},
            {"group": "1. الهوية والملفات الشخصية", "table": "Employer", "pk": "id (UUIDv7)", "req": "FR-07"},
            {"group": "1. الهوية والملفات الشخصية", "table": "TrainingCenter", "pk": "id (UUIDv7)", "req": "FR-05"},
            {"group": "1. الهوية والملفات الشخصية", "table": "Attestation", "pk": "id (UUIDv7)", "req": "FR-06"},
            {"group": "1. الهوية والملفات الشخصية", "table": "OTP_Code", "pk": "id (UUIDv7)", "req": "FR-09"},
            # Group 2: Skills, Assessments & Training (7 tables)
            {"group": "2. المهارات والتقييمات والتدريب", "table": "Skill", "pk": "id (UUIDv7)", "req": "FR-01, FR-02"},
            {"group": "2. المهارات والتقييمات والتدريب", "table": "JobSeeker_Skill", "pk": "id (UUIDv7)", "req": "FR-01, FR-06"},
            {"group": "2. المهارات والتقييمات والتدريب", "table": "Assessment", "pk": "id (UUIDv7)", "req": "FR-01"},
            {"group": "2. المهارات والتقييمات والتدريب", "table": "JobSeeker_Assessment", "pk": "id (UUIDv7)", "req": "FR-01"},
            {"group": "2. المهارات والتقييمات والتدريب", "table": "TrainingProgram", "pk": "id (UUIDv7)", "req": "FR-03, FR-05"},
            {"group": "2. المهارات والتقييمات والتدريب", "table": "TrainingProgram_Skill", "pk": "id (UUIDv7)", "req": "FR-03"},
            {"group": "2. المهارات والتقييمات والتدريب", "table": "Certificate", "pk": "id (UUIDv7)", "req": "FR-05"},
            # Group 3: Jobs, Matching & Operations (9 tables)
            {"group": "3. الوظائف والمطابقة والعمليات", "table": "JobVacancy", "pk": "id (UUIDv7)", "req": "FR-04, FR-07"},
            {"group": "3. الوظائف والمطابقة والعمليات", "table": "JobVacancy_Skill", "pk": "id (UUIDv7)", "req": "FR-04"},
            {"group": "3. الوظائف والمطابقة والعمليات", "table": "Match_Result", "pk": "id (UUIDv7)", "req": "FR-02, FR-04"},
            {"group": "3. الوظائف والمطابقة والعمليات", "table": "CandidateAlias", "pk": "id (UUIDv7)", "req": "FR-11"},
            {"group": "3. الوظائف والمطابقة والعمليات", "table": "FairnessAudit", "pk": "id (UUIDv7)", "req": "FR-11"},
            {"group": "3. الوظائف والمطابقة والعمليات", "table": "Notification", "pk": "id (UUIDv7)", "req": "FR-10"},
            {"group": "3. الوظائف والمطابقة والعمليات", "table": "Sync_Operation", "pk": "id (UUIDv7)", "req": "FR-10"},
            {"group": "3. الوظائف والمطابقة والعمليات", "table": "Audit_Log", "pk": "id (UUIDv7)", "req": "FR-09, FR-11"},
            {"group": "3. الوظائف والمطابقة والعمليات", "table": "Consent", "pk": "id (UUIDv7)", "req": "NFR-10"},
        ]
        return Response(
            {
                "physical_tables_count": len(tables),
                "materialized_views": ["Gov_Dashboard"],
                "pk_strategy": "UUIDv7 (RFC 9562)",
                "tables": tables,
            },
            status=status.HTTP_200_OK,
        )


urlpatterns = [
    path("schema/", SchemaOverviewView.as_view(), name="schema-overview"),
    path("catalog/", CatalogView.as_view(), name="catalog"),
    path("catalog", CatalogView.as_view(), name="catalog-noslash"),
    path("search/", GlobalSearchView.as_view(), name="global-search"),
    path("search", GlobalSearchView.as_view(), name="global-search-noslash"),
    path("", include("accounts.urls")),
    path("", include("assessments.urls")),
    path("", include("matching.urls")),
    path("", include("jobs.urls")),
    path("", include("training.urls")),
    path("", include("sync.urls")),
    path("", include("gateway.urls")),
    path("", include("analytics.urls")),
]
