#!/bin/bash
# Startup script for Render.com deployment
# This runs migrations before starting the server

set -e  # Exit on error

echo "🔍 Checking database connection..."

echo "📦 Running database migrations..."
alembic upgrade head

if [ $? -eq 0 ]; then
    echo "✅ Migrations completed successfully"
else
    echo "❌ Migrations failed!"
    exit 1
fi

echo "🚀 Starting FastAPI server..."
exec uvicorn app.main:app --host 0.0.0.0 --port $PORT
