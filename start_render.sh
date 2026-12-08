#!/usr/bin/env bash
set -euo pipefail
export OPENBLAS_NUM_THREADS=1
export OMP_NUM_THREADS=1
export MKL_NUM_THREADS=1
python backend/manage.py migrate --noinput
python backend/seed_mvp_data.py
exec gunicorn config.wsgi:application \
  --chdir backend \
  --bind "0.0.0.0:${PORT:-8000}" \
  --workers 2 \
  --threads 4 \
  --timeout 120
