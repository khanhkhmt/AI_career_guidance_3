#!/bin/sh
set -e

echo "==> Running database migrations..."
python manage.py migrate --noinput

echo "==> Seeding demo data (idempotent)..."
python manage.py seed_demo

echo "==> Starting Django..."
exec python manage.py runserver 0.0.0.0:8000
