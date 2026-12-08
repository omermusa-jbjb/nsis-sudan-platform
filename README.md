# منصة ذكاء المهارات الوطنية (National Skills Intelligence Platform - MVP)

نموذج أولي برمجي متكامل (Full-Stack Working MVP) مبني وفق المواصفات الهندسية والمعمارية المعتمدة في الفصل الخامس.

## الهيكل المعماري للمشروع (5-Tier Layered Architecture)

- `backend/`: خادم الأعمال بنمط الأحادي المعياري (Django 5 + Django REST Framework) موزع على 8 تطبيقات:
  - `accounts`: التسجيل، التحقق (سوداباس / OTP / التزكية المجتمعية)، الأدوار الستة، تشفير الحقول الحساسة، والموافقات (`Consent`).
  - `assessments`: الكتالوج الوطني للمهارات (`Skill`)، التقييمات العملية (`Assessment`)، والمحاولات (`JobSeeker_Assessment`).
  - `matching`: تحليل الفجوة المهارية، التوصيات التدريبية، المطابقة الوظيفية (`Match_Result`)، والاعتراضات.
  - `jobs`: الشواغر الوظيفية (`JobVacancy`)، أوزان المهارات (`JobVacancy_Skill`)، والفرز المقنّع (`CandidateAlias`).
  - `training`: مراكز التدريب، البرامج التدريبية (`TrainingProgram`)، والشهادات الرقمية برمز QR (`Certificate`).
  - `analytics`: لوحة المؤشرات الوطنية (`Gov_Dashboard`)، تدقيق العدالة الخوارزمية (`FairnessAudit`)، وسجل التدقيق الإلحاقي (`Audit_Log`).
  - `sync`: طابور المزامنة للعمل دون اتصال (`Sync_Operation`) بمعرّفات `UUIDv7` وضمان عدم التكرار (`client_op_id`).
  - `gateway`: بوابة الهواتف الأساسية (`USSD *XXX#` وأوامر `SMS`).
- `ai_service/`: محرك الذكاء الاصطناعي المستقل بلا حالة (`FastAPI` + `Scikit-learn GBDT` + `IsotonicRegression` + `Feature-Attribution XAI`؛ والترقية إلى `LightGBM`/`SHAP` مخططة للمرحلة الثانية).
- `frontend/`: تطبيق الويب التقدمي (`React 18` + `Workbox PWA` + `IndexedDB`) بواجهة عربية `RTL`.
