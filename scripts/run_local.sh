#!/usr/bin/env bash
# Local development startup script
set -e

echo "🔧 Setting up Analytics Platform..."

# Create and activate virtual environment
if [ ! -d "venv" ]; then
    python3 -m venv venv
    echo "✅ Virtual environment created"
fi
source venv/bin/activate

# Install dependencies
pip install -r requirements.txt -q
echo "✅ Dependencies installed"

# Copy .env if missing
if [ ! -f ".env" ]; then
    cp .env.example .env
    echo "✅ .env file created from template — please update credentials"
fi

# Initialize DB tables
python -c "from backend.database import init_db; init_db()" 2>/dev/null && echo "✅ Database tables ready" || echo "⚠️  DB init skipped (check .env)"

# Seed data
echo "🌱 Seeding sample data..."
python backend/utils/seed_data.py

# Start API in background
echo "🚀 Starting API server on http://localhost:8000 ..."
uvicorn backend.main:app --reload --host 0.0.0.0 --port 8000 &
API_PID=$!

sleep 2

# Start Dashboard
echo "📊 Starting Dashboard on http://localhost:8501 ..."
streamlit run frontend/dashboard.py --server.port 8501

# Cleanup on exit
trap "kill $API_PID 2>/dev/null" EXIT
