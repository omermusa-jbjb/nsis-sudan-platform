@echo off
chcp 65001 >nul
set OPENBLAS_NUM_THREADS=1
set OMP_NUM_THREADS=1
set MKL_NUM_THREADS=1
echo ============================================================================
echo   National Skills Intelligence Platform - MVP Launcher (Isolated .venv)
echo ============================================================================
cd /d "%~dp0"

echo [1/4] Activating isolated virtual environment (.venv)...
call ".venv\Scripts\activate.bat"

echo [2/4] Applying database migrations and seeding Sudanese demo data...
cd backend
python manage.py migrate --noinput
python seed_mvp_data.py
cd ..

echo [3/4] Starting Stateless AI Service (FastAPI) on http://127.0.0.1:8001 ...
start "AI Service (FastAPI :8001)" cmd /c "call .venv\Scripts\activate.bat && python -m uvicorn ai_service.main:app --host 127.0.0.1 --port 8001"

echo [4/4] Starting Django Backend + React 18 PWA on http://127.0.0.1:8000 ...
timeout /t 2 /nobreak >nul
start "" "http://127.0.0.1:8000"
cd backend
python manage.py runserver 127.0.0.1:8000
