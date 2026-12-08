# ============================================================================
# سكريبت التشغيل الفوري لمنصة ذكاء المهارات الوطنية (NSIS)
# ============================================================================
Set-Location "C:\Users\HP\.gemini\antigravity\scratch\national-skills-platform\backend"
Write-Host "🇸🇩 [1/4] تهيئة قاعدة البيانات والمهارات الوطنية..." -ForegroundColor Green
& "..\.venv\Scripts\python.exe" manage.py migrate --noinput
& "..\.venv\Scripts\python.exe" manage.py seed_initial_data

Write-Host "🤖 [2/4] تشغيل خدمة الذكاء الاصطناعي المستقلة على http://127.0.0.1:8001 ..." -ForegroundColor Cyan
Start-Process -FilePath "..\.venv\Scripts\python.exe" -ArgumentList "-m uvicorn ai_service.main:app --host 127.0.0.1 --port 8001" -WorkingDirectory "C:\Users\HP\.gemini\antigravity\scratch\national-skills-platform" -WindowStyle Minimized

Write-Host "🌐 [3/4] فتح منصة ذكاء المهارات الوطنية (NSIS) على http://127.0.0.1:8000 ..." -ForegroundColor Yellow
Start-Process "http://127.0.0.1:8000"

Write-Host "🚀 [4/4] تشغيل الخادم الرئيسي عالي التزامن (Uvicorn ASGI/WSGI) على المنفذ 8000..." -ForegroundColor Green
& "..\.venv\Scripts\python.exe" -m uvicorn config.asgi:application --host 127.0.0.1 --port 8000
