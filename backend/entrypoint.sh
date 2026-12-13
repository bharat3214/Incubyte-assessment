#!/bin/sh
# entrypoint.sh — runs inside the backend container on every start.
# Order: wait for DB → run migrations → seed admin → start server.

set -e

echo "⏳  Waiting for PostgreSQL at ${POSTGRES_HOST}:${POSTGRES_PORT}..."

# Poll until Postgres accepts connections (max 60 s)
RETRIES=30
until python -c "
import psycopg2, os, sys
try:
    psycopg2.connect(
        host=os.environ['POSTGRES_HOST'],
        port=os.environ['POSTGRES_PORT'],
        user=os.environ['POSTGRES_USER'],
        password=os.environ['POSTGRES_PASSWORD'],
        dbname=os.environ['POSTGRES_DB'],
    )
    sys.exit(0)
except Exception:
    sys.exit(1)
" 2>/dev/null; do
  RETRIES=$((RETRIES - 1))
  if [ "$RETRIES" -le 0 ]; then
    echo "❌  PostgreSQL did not become ready in time. Aborting."
    exit 1
  fi
  echo "   ...not ready yet ($RETRIES retries left)"
  sleep 2
done

echo "✅  PostgreSQL is ready."

echo "🔄  Running Alembic migrations..."
alembic upgrade head

echo "🌱  Seeding admin user..."
python seed.py

echo "🚀  Starting Uvicorn..."
exec uvicorn app.main:app --host 0.0.0.0 --port "${BACKEND_PORT:-8000}"
