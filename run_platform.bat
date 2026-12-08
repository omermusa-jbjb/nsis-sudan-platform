@echo off
chcp 65001 >nul
echo ============================================================================
echo   منصة ذكاء المهارات الوطنية (NSIS — National Skills Intelligence Platform)
echo ============================================================================
cd /d "C:\Users\HP\.gemini\antigravity\scratch\national-skills-platform\backend"
echo [1/4] تطبيق ترحيلات قاعدة البيانات والبيانات الأولية...
"..\.venv\Scripts\python.exe" manage.py migrate --noinput
"..\.venv\Scripts\python.exe" manage.py seed_initial_data
echo [2/4] تشغيل خدمة الذكاء الاصطناعي المستقلة (FastAPI :8001)...
start "NSIS AI Service" /min cmd /c "cd /d C:\Users\HP\.gemini\antigravity\scratch\national-skills-platform && .\.venv\Scripts\python.exe -m uvicorn ai_service.main:app --host 127.0.0.1 --port 8001"
echo [3/4] فتح المتصفح على http://127.0.0.1:8000 ...
start "" "http://127.0.0.1:8000"
echo [4/4] تشغيل خادم المنصة الرئيسي (Django :8000)...
"..\.venv\Scripts\python.exe" manage.py runserver 127.0.0.1:8000
