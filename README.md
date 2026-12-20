# NSIS — منصة ذكاء المهارات الوطنية
### National Skills Intelligence Platform (MVP)

منصة متكاملة لتقييم المهارات، والتوصية بالتدريب، والمطابقة الوظيفية العادلة في السودان — بواجهة عربية أولًا تعمل دون اتصال.

A full-stack MVP for skills assessment, training recommendations, and fair job matching in Sudan, with an Arabic-first, offline-capable PWA.

**🌐 التجربة الحية / Live demo:** https://nsis-sudan-platform.onrender.com

> ملحوظة: أول تحميل قد يستغرق حتى دقيقة على خطة Render المجانية أثناء إيقاظ الخدمة. / First load may take up to a minute on Render's free tier while the service wakes up.


## لقطات من المنصة / Screenshots

| الصفحة الرئيسية / Home | نبذة عن المنصة / About |
|---|---|
| ![NSIS home](assets/screenshot/home.jfif) | ![About NSIS](assets/screenshot/about.jfif) |

![NSIS Verify — certificate verification](assets/screenshot/Verify.jfif)
*خدمة التحقق العام من الشهادات الرقمية / Public certificate verification (NSIS Verify)*

## لماذا هذه المنصة؟ / Why NSIS?

يواجه الباحثون عن عمل صعوبة في إثبات مهاراتهم، وتواجه جهات التوظيف صعوبة في فرز المرشحين بعدالة، بينما لا تصل برامج التدريب دائمًا إلى من يحتاجها. تجمع NSIS هذه الأطراف في نظام واحد: تقييم عملي للمهارات، تحليل للفجوة المهارية بالذكاء الاصطناعي، توصيات تدريبية، ومطابقة وظيفية مقنّعة الهوية للحد من التحيز.

Job seekers struggle to prove their skills, employers struggle to screen fairly, and training does not always reach the people who need it. NSIS connects all three: practical skills assessment, AI-driven skill-gap analysis, training recommendations, and identity-masked job matching to reduce bias.

## المميزات / Features

- **الحسابات والأدوار:** تسجيل وتحقق متعدد القنوات، ستة أدوار، تشفير الحقول الحساسة، وإدارة الموافقات
- **التقييمات:** كتالوج وطني للمهارات وتقييمات عملية بمحاولات موثقة
- **المطابقة الذكية:** تحليل فجوة مهارية وتوصيات تدريبية ومطابقة وظيفية قابلة للاعتراض
- **التوظيف العادل:** فرز مقنّع الهوية وتدقيق عدالة خوارزمية
- **التدريب والشهادات:** مراكز وبرامج تدريبية وشهادات رقمية برمز QR
- **العمل دون اتصال:** تطبيق PWA عربي RTL مع مزامنة لاحقة آمنة دون تكرار
- **بوابة الهواتف الأساسية:** تصميم أوامر USSD/SMS لمن لا يملكون هواتف ذكية
- **الحوكمة:** لوحة مؤشرات وطنية وسجل تدقيق إلحاقي

## التقنيات / Tech stack

| Layer | Technology |
|---|---|
| Backend | Django 5 + Django REST Framework (modular monolith) |
| AI service | FastAPI + scikit-learn (GBDT, calibrated probabilities, feature attribution) |
| Frontend | React 18 PWA, Workbox, IndexedDB, Arabic RTL + English i18n |
| Data | PostgreSQL 16, Redis 7 |
| Infrastructure | Docker Compose, Nginx, Gunicorn, Render (`render.yaml`) |
| Testing | pytest + pytest-django |

## الهيكل / Architecture

```text
backend/      Django apps: accounts, assessments, matching, jobs,
              training, analytics, sync, gateway
ai_service/   Stateless FastAPI inference service
frontend/     React 18 PWA (offline-first)
nginx/        Edge reverse proxy
docker-compose.yml   Full local stack: Postgres, Redis, AI, Django, Nginx
render.yaml          Render deployment blueprint
```

## التشغيل محليًا / Run locally

```bash
git clone https://github.com/omermusa-jbjb/nsis-sudan-platform.git
cd nsis-sudan-platform
cp .env.example .env   # then set your own secrets
docker compose up --build
```

ثم افتح الواجهة عبر Nginx على المنفذ 80، وواجهة API على المنفذ 8000، وخدمة الذكاء الاصطناعي على المنفذ 8001.

> ⚠️ غيّر كل القيم الافتراضية في `.env` قبل أي نشر حقيقي. لا ترفع ملف `.env` إلى GitHub.

## الاختبارات / Tests

```bash
cd backend
pytest
```

## الحالة / Status

نموذج أولي متكامل (MVP) — بُني وفق مواصفات معمارية موثقة، ويشمل مسارات التقييم والمطابقة والتدريب والتحليلات. الترقية المخططة للمرحلة الثانية: LightGBM + SHAP في خدمة الذكاء الاصطناعي.

## المؤلف / Author

**Omar Musa** — [@omermusa-jbjb](https://github.com/omermusa-jbjb)
