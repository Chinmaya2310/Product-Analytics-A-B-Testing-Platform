# 📊 Product Analytics & A/B Testing Platform

> An end-to-end analytics platform simulating the infrastructure used by Meta, Amazon, and Netflix —
> featuring user behaviour tracking, funnel analysis, retention analytics, and statistically valid A/B experiments.

---

## 📋 Table of Contents

1. [Project Overview](#1-project-overview)
2. [Features at a Glance](#2-features-at-a-glance)
3. [Tech Stack](#3-tech-stack)
4. [System Architecture](#4-system-architecture)
5. [Project Structure](#5-project-structure)
6. [Prerequisites — Install Everything First](#6-prerequisites--install-everything-first)
   - [6.1 Install Python 3.11](#61-install-python-311)
   - [6.2 Install PostgreSQL 15](#62-install-postgresql-15)
   - [6.3 Install Docker & Docker Compose](#63-install-docker--docker-compose)
   - [6.4 Install Git](#64-install-git)
7. [Method A — Run with Docker (Recommended)](#7-method-a--run-with-docker-recommended)
8. [Method B — Run Locally without Docker](#8-method-b--run-locally-without-docker)
   - [8.1 Clone the Repository](#81-clone-the-repository)
   - [8.2 Create a Virtual Environment](#82-create-a-virtual-environment)
   - [8.3 Install Python Dependencies](#83-install-python-dependencies)
   - [8.4 Set Up PostgreSQL Database](#84-set-up-postgresql-database)
   - [8.5 Configure Environment Variables](#85-configure-environment-variables)
   - [8.6 Initialise the Database Schema](#86-initialise-the-database-schema)
   - [8.7 Seed Sample Data](#87-seed-sample-data)
   - [8.8 Start the FastAPI Backend](#88-start-the-fastapi-backend)
   - [8.9 Start the Streamlit Dashboard](#89-start-the-streamlit-dashboard)
   - [8.10 Verify Everything is Working](#810-verify-everything-is-working)
9. [Using the API](#9-using-the-api)
   - [9.1 Interactive API Docs (Swagger UI)](#91-interactive-api-docs-swagger-ui)
   - [9.2 Track User Events](#92-track-user-events)
   - [9.3 View KPIs](#93-view-kpis)
   - [9.4 Run a Funnel Analysis](#94-run-a-funnel-analysis)
   - [9.5 View Retention Matrix](#95-view-retention-matrix)
10. [Running A/B Experiments — End-to-End](#10-running-ab-experiments--end-to-end)
    - [10.1 Create an Experiment](#101-create-an-experiment)
    - [10.2 Start the Experiment](#102-start-the-experiment)
    - [10.3 Assign Users to Variants](#103-assign-users-to-variants)
    - [10.4 Record Conversions](#104-record-conversions)
    - [10.5 Read Statistical Results](#105-read-statistical-results)
    - [10.6 Calculate Sample Size Before Starting](#106-calculate-sample-size-before-starting)
11. [Machine Learning Features](#11-machine-learning-features)
    - [11.1 Churn Prediction](#111-churn-prediction)
    - [11.2 Customer Segmentation](#112-customer-segmentation)
12. [KPIs & Metrics Reference](#12-kpis--metrics-reference)
13. [Running the Test Suite](#13-running-the-test-suite)
14. [Docker Reference Commands](#14-docker-reference-commands)
15. [CI/CD Pipeline](#15-cicd-pipeline)
16. [Troubleshooting](#16-troubleshooting)
17. [Future Roadmap](#17-future-roadmap)

---

## 1. Project Overview

This platform gives product teams a complete analytics stack:

| Capability | What it does |
|---|---|
| **Event Tracking** | Capture signup, login, purchase, page view, add-to-cart events |
| **Funnel Analysis** | See where users drop off on the way to conversion |
| **Retention** | Cohort heatmaps showing week-by-week user retention |
| **A/B Testing** | Create experiments, assign variants, measure significance |
| **Churn Prediction** | ML models (XGBoost, Random Forest, Logistic Regression) predict which users will churn |
| **Segmentation** | K-Means clusters users into Power Users, Casual, At-Risk, New |
| **Dashboard** | Interactive Streamlit app with Plotly charts for all of the above |

---

## 2. Features at a Glance

### 🔍 Product Analytics
| Feature | Description |
|---|---|
| User Event Tracking | POST events with arbitrary JSON properties |
| Funnel Analysis | Multi-step ordered conversion with drop-off rates |
| Retention Analysis | N-week cohort retention matrix |
| Cohort Analysis | Revenue and behaviour by acquisition month |
| Customer Segmentation | K-Means on Recency / Frequency / Monetary |
| KPI Monitoring | DAU, WAU, MAU, stickiness, churn, revenue |

### 🧪 A/B Testing Engine
| Feature | Description |
|---|---|
| Experiment Creation | Named experiments with multiple weighted variants |
| Variant Assignment | Deterministic MD5-hash assignment (no DB lookup needed) |
| Conversion Tracking | Record conversions with optional revenue value |
| Statistical Testing | Two-proportion z-test, two-tailed |
| Confidence Intervals | Wilson score intervals per variant |
| Sample Size Calculator | Power-analysis based minimum sample size |

### 📈 Interactive Dashboard (5 pages)
- **Overview** — KPI cards + DAU trend + event breakdown bar chart
- **Funnels** — interactive funnel chart + step table
- **Retention** — colour-coded cohort heatmap
- **A/B Testing** — experiment list + results + sample-size calculator
- **ML Insights** — churn gauge + segment pie + revenue by segment

---

## 3. Tech Stack

```
Language:       Python 3.11
API Framework:  FastAPI 0.111  (auto-generates OpenAPI / Swagger docs)
Database:       PostgreSQL 15  (JSONB event properties, indexed)
ORM:            SQLAlchemy 2.0
Data:           Pandas 2.2, NumPy 1.26
Statistics:     SciPy 1.13, Statsmodels 0.14
ML:             Scikit-learn 1.4, XGBoost 2.0
Visualisation:  Plotly 5.22, Streamlit 1.34
Deployment:     Docker 24, Docker Compose v2
CI/CD:          GitHub Actions
Testing:        pytest 8.2 + pytest-cov
```

---

## 4. System Architecture

```
+----------------------------------------------------------+
|                     CLIENT LAYER                         |
|    Web App  /  Mobile SDK  /  curl  /  Python SDK        |
+---------------------------+------------------------------+
                            | HTTP / JSON
+---------------------------v------------------------------+
|                    FastAPI  (port 8000)                  |
|  /api/events   /api/analytics   /api/experiments  /api/ml|
+--------+------------------+------------------+----------+
         |                  |                  |
         v                  v                  v
+--------+--------+  +------+------+  +--------+--------+
|  Event Tracking |  |  Analytics  |  |   A/B Engine    |
|  - track        |  |  Engine     |  |  - assign       |
|  - batch track  |  |  - retention|  |  - convert      |
|  - user history |  |  - funnels  |  |  - z-test       |
+-----------------+  |  - cohorts  |  |  - sample size  |
                     +------+------+  +--------+--------+
                            |                  |
                     +------v------------------v------+
                     |        PostgreSQL 15           |
                     |  users / events / experiments  |
                     |  experiment_assignments        |
                     +---------------+----------------+
                                     |
                     +---------------v----------------+
                     |         ML Services            |
                     |  ChurnPredictor (XGB/RF/LR)   |
                     |  SegmentationService (KMeans)  |
                     +---------------+----------------+
                                     |
                     +---------------v----------------+
                     |    Streamlit Dashboard         |
                     |         (port 8501)            |
                     +--------------------------------+
```

---

## 5. Project Structure

```
analytics_platform/
|
+-- README.md                  <-- You are here
+-- requirements.txt           <-- All Python dependencies
+-- .env.example               <-- Copy this to .env and fill in your values
+-- .gitignore
+-- pytest.ini
|
+-- backend/                   <-- FastAPI application
|   +-- main.py                <-- App entry point; registers all routers
|   +-- config.py              <-- Reads settings from .env file
|   +-- database.py            <-- SQLAlchemy engine, session, init_db()
|   |
|   +-- api/                   <-- One file per domain
|   |   +-- events.py          <-- POST /api/events/track  (event ingestion)
|   |   +-- analytics.py       <-- GET  /api/analytics/*   (KPIs, funnels, retention)
|   |   +-- experiments.py     <-- A/B experiment CRUD + assign + convert + results
|   |   +-- ml.py              <-- Churn prediction + segmentation endpoints
|   |
|   +-- core/                  <-- Pure business logic (no HTTP concerns)
|   |   +-- stats.py           <-- z-test, Wilson CI, sample-size formula
|   |   +-- ab_engine.py       <-- Variant assignment, results, significance
|   |   +-- analytics_engine.py<-- Retention matrix, funnel, cohort revenue
|   |   +-- kpi_engine.py      <-- DAU/WAU/MAU, churn rate, revenue/user
|   |
|   +-- models/                <-- SQLAlchemy ORM models (map to DB tables)
|   |   +-- user.py            <-- Table: users
|   |   +-- event.py           <-- Table: events  (JSONB properties column)
|   |   +-- experiment.py      <-- Tables: experiments, experiment_assignments
|   |
|   +-- services/              <-- ML model wrappers
|   |   +-- churn_predictor.py <-- Trains & serves LR / RF / XGBoost
|   |   +-- segmentation.py    <-- K-Means on RFM features
|   |
|   +-- utils/
|       +-- seed_data.py       <-- Generates 500 users + ~50k events + 3 experiments
|
+-- frontend/
|   +-- dashboard.py           <-- Streamlit dashboard (5 pages)
|
+-- tests/
|   +-- test_analytics.py      <-- Unit tests: stats functions + analytics engine
|   +-- test_ab_testing.py     <-- Unit tests: variant assignment + z-test
|   +-- test_api.py            <-- Integration tests: all FastAPI endpoints
|
+-- docker/
|   +-- Dockerfile.backend     <-- Python 3.11-slim image for FastAPI
|   +-- Dockerfile.frontend    <-- Python 3.11-slim image for Streamlit
|   +-- docker-compose.yml     <-- Orchestrates DB + backend + frontend
|
+-- docs/
|   +-- API.md                 <-- Full API reference with request/response examples
|   +-- AB_TESTING.md          <-- A/B testing statistical guide
|   +-- ARCHITECTURE.md        <-- Architecture decisions
|
+-- scripts/
|   +-- init_db.sql            <-- Raw SQL to create all tables + indexes
|   +-- run_local.sh           <-- One-command local startup script
|
+-- .github/
    +-- workflows/
        +-- ci.yml             <-- GitHub Actions: lint -> test -> build -> deploy
```

---

## 6. Prerequisites — Install Everything First

Before running anything, make sure you have the following installed on your machine.

---

### 6.1 Install Python 3.11

**Ubuntu / Debian:**
```bash
sudo apt update
sudo apt install -y python3.11 python3.11-venv python3.11-dev python3-pip
python3.11 --version
# Expected output: Python 3.11.x
```

**macOS (with Homebrew):**
```bash
brew install python@3.11
python3.11 --version
```

**Windows:**
1. Go to https://www.python.org/downloads/release/python-3110/
2. Download `Python 3.11.x` Windows installer (64-bit)
3. Run the installer — **tick "Add Python to PATH"**
4. Open Command Prompt and verify:
```cmd
python --version
# Expected: Python 3.11.x
```

---

### 6.2 Install PostgreSQL 15

**Ubuntu / Debian:**
```bash
sudo apt update
sudo apt install -y postgresql postgresql-contrib
sudo systemctl start postgresql
sudo systemctl enable postgresql

# Verify
psql --version
# Expected: psql (PostgreSQL) 15.x
```

**macOS:**
```bash
brew install postgresql@15
brew services start postgresql@15

# Add to PATH (add this line to ~/.zshrc or ~/.bashrc)
export PATH="/opt/homebrew/opt/postgresql@15/bin:$PATH"
source ~/.zshrc

psql --version
```

**Windows:**
1. Download from https://www.enterprisedb.com/downloads/postgres-postgresql-downloads
2. Run installer, choose port **5432** (default), set a **superuser password** (remember it!)
3. Make sure pgAdmin and PostgreSQL service are both installed
4. Open SQL Shell (psql) from Start Menu to verify

---

### 6.3 Install Docker & Docker Compose

> Only needed for Method A (Docker). Skip if using Method B (local).

**Ubuntu:**
```bash
sudo apt update
sudo apt install -y docker.io docker-compose-plugin
sudo usermod -aG docker $USER
newgrp docker

docker --version
docker compose version
```

**macOS / Windows:**
1. Download Docker Desktop from https://www.docker.com/products/docker-desktop/
2. Install and start Docker Desktop
3. Verify in terminal:
```bash
docker --version
docker compose version
```

---

### 6.4 Install Git

**Ubuntu:**
```bash
sudo apt install -y git
git --version
```

**macOS:**
```bash
brew install git
```

**Windows:**
1. Download from https://git-scm.com/download/win
2. Install with default settings
3. Open Git Bash and verify: `git --version`

---

## 7. Method A — Run with Docker (Recommended)

This is the easiest way. Docker starts PostgreSQL, FastAPI, and Streamlit automatically — no manual DB setup needed.

### Step 1 — Extract the project

```bash
# If you downloaded the ZIP file:
unzip analytics_platform.zip
cd analytics_platform

# OR if cloning from Git:
git clone https://github.com/your-org/analytics-platform.git
cd analytics-platform
```

### Step 2 — Create your environment file

```bash
cp .env.example .env
```

Open `.env` in any text editor. The defaults work for Docker without any changes:

```env
DATABASE_URL=postgresql://analytics_user:analytics_pass@analytics_db:5432/analytics_db
SECRET_KEY=change-this-in-production
DEBUG=True
APP_ENV=development
API_HOST=0.0.0.0
API_PORT=8000
STREAMLIT_PORT=8501
API_BASE_URL=http://localhost:8000
```

### Step 3 — Build and start all services

```bash
docker compose -f docker/docker-compose.yml up --build
```

You will see output from three containers starting up:
- `analytics_db` — PostgreSQL database
- `analytics_backend` — FastAPI API server
- `analytics_frontend` — Streamlit dashboard

> First build takes 3–5 minutes (downloading base images and installing packages).
> Subsequent starts take under 10 seconds.

Wait until you see lines like:
```
analytics_backend  | INFO:     Application startup complete.
analytics_frontend | You can now view your Streamlit app in your browser.
```

### Step 4 — Seed the database with sample data

Open a **new terminal** (keep the first one running) and run:

```bash
docker exec analytics_backend python backend/utils/seed_data.py
```

Expected output:
```
Seeding analytics platform...
Seeded 500 users
Seeded 49832 events
Seeded 3 experiments
Seeding complete!
```

### Step 5 — Open in your browser

| Service | URL |
|---|---|
| 📊 Streamlit Dashboard | http://localhost:8501 |
| 🔌 FastAPI Swagger UI | http://localhost:8000/docs |
| 📄 FastAPI ReDoc | http://localhost:8000/redoc |
| ❤️ Health Check | http://localhost:8000/health |

### Step 6 — Stop all services

```bash
# Stop but keep data
docker compose -f docker/docker-compose.yml down

# Stop AND delete all data (clean slate)
docker compose -f docker/docker-compose.yml down -v
```

---

## 8. Method B — Run Locally without Docker

Use this method if you prefer not to use Docker, or want to develop and modify the code.

---

### 8.1 Clone the Repository

```bash
# If you have the ZIP:
unzip analytics_platform.zip
cd analytics_platform

# If cloning from Git:
git clone https://github.com/your-org/analytics-platform.git
cd analytics-platform
```

---

### 8.2 Create a Virtual Environment

A virtual environment keeps project dependencies isolated from your system Python.

**Linux / macOS:**
```bash
python3.11 -m venv venv
source venv/bin/activate

# Your terminal prompt should now show (venv) at the start
# Example: (venv) user@machine:~/analytics_platform$
```

**Windows (Command Prompt):**
```cmd
python -m venv venv
venv\Scripts\activate.bat
```

**Windows (PowerShell):**
```powershell
python -m venv venv
venv\Scripts\Activate.ps1
# If you get an error, run first: Set-ExecutionPolicy -Scope CurrentUser RemoteSigned
```

> ⚠️ Always activate the virtual environment before running any project commands.
> You must redo this step every time you open a new terminal window.

---

### 8.3 Install Python Dependencies

With your virtual environment active:

```bash
pip install --upgrade pip
pip install -r requirements.txt
```

This installs ~25 packages. Expected time: 2–4 minutes depending on internet speed.

Verify key packages installed correctly:
```bash
python -c "import fastapi, sqlalchemy, pandas, scipy, xgboost, streamlit; print('All packages OK')"
# Expected: All packages OK
```

---

### 8.4 Set Up PostgreSQL Database

#### 8.4.1 — Start the PostgreSQL service

**Linux:**
```bash
sudo systemctl start postgresql
sudo systemctl status postgresql
# Look for: Active: active (running)
```

**macOS:**
```bash
brew services start postgresql@15
# OR
pg_ctl -D /opt/homebrew/var/postgresql@15 start
```

**Windows:**
- Open Services (Win + R → `services.msc`)
- Find `postgresql-x64-15` and click **Start**
- OR open pgAdmin 4 which starts the service automatically

#### 8.4.2 — Create the database user and database

**Linux / macOS:**
```bash
# Switch to the postgres system user
sudo -u postgres psql

# Inside the psql prompt, run these commands one by one:
CREATE USER analytics_user WITH PASSWORD 'analytics_pass';
CREATE DATABASE analytics_db OWNER analytics_user;
GRANT ALL PRIVILEGES ON DATABASE analytics_db TO analytics_user;
\q
```

**Windows (using SQL Shell / psql):**
```sql
-- Open SQL Shell from Start Menu, connect as postgres superuser
-- Then run:
CREATE USER analytics_user WITH PASSWORD 'analytics_pass';
CREATE DATABASE analytics_db OWNER analytics_user;
GRANT ALL PRIVILEGES ON DATABASE analytics_db TO analytics_user;
\q
```

#### 8.4.3 — Test the connection

```bash
psql -U analytics_user -d analytics_db -h localhost -c "SELECT version();"
# Enter password: analytics_pass
# Expected: shows PostgreSQL version info
```

---

### 8.5 Configure Environment Variables

```bash
cp .env.example .env
```

Open `.env` in a text editor:

```env
# For local development (NOT Docker), use localhost:
DATABASE_URL=postgresql://analytics_user:analytics_pass@localhost:5432/analytics_db

SECRET_KEY=my-local-dev-secret-key-change-in-production
DEBUG=True
APP_ENV=development
API_HOST=0.0.0.0
API_PORT=8000
STREAMLIT_PORT=8501
API_BASE_URL=http://localhost:8000
```

> ✅ Save the file. The application reads this file automatically on startup.

---

### 8.6 Initialise the Database Schema

This creates all the required tables in PostgreSQL.

**Option A — via Python (recommended):**
```bash
python -c "from backend.database import init_db; init_db(); print('Schema created successfully')"
# Expected: Schema created successfully
```

**Option B — via raw SQL:**
```bash
psql -U analytics_user -d analytics_db -h localhost -f scripts/init_db.sql
# Enter password: analytics_pass
# Expected: CREATE TABLE x4, CREATE INDEX x6
```

Verify tables were created:
```bash
psql -U analytics_user -d analytics_db -h localhost -c "\dt"
# Expected output:
#  Schema |           Name             | Type  |     Owner
# --------+----------------------------+-------+----------------
#  public | events                     | table | analytics_user
#  public | experiment_assignments     | table | analytics_user
#  public | experiments                | table | analytics_user
#  public | users                      | table | analytics_user
```

---

### 8.7 Seed Sample Data

Load realistic demo data so the dashboard has something to show:

```bash
python backend/utils/seed_data.py
```

Expected output:
```
Seeding analytics platform...
Seeded 500 users
Seeded 49832 events
Seeded 3 experiments
Seeding complete!
```

This creates:
- **500 users** across 8 countries, 5 acquisition channels, 3 plan tiers
- **~50,000 events** spread over the past 90 days (page views, signups, purchases, etc.)
- **3 A/B experiments** already running with assigned users and conversions:
  - `exp_checkout_flow` — New Checkout Flow (control vs simplified_checkout)
  - `exp_pricing_page` — Pricing Page Redesign (monthly_first vs annual_first)
  - `exp_onboarding` — Onboarding Flow v2 (video vs interactive)

---

### 8.8 Start the FastAPI Backend

```bash
uvicorn backend.main:app --reload --host 0.0.0.0 --port 8000
```

You should see:
```
INFO:     Uvicorn running on http://0.0.0.0:8000 (Press CTRL+C to quit)
INFO:     Started reloader process
INFO:     Started server process
INFO:     Waiting for application startup.
INFO:     Application startup complete.
```

> The `--reload` flag automatically restarts the server when you change any Python file.
> Remove it in production.

Test the API is running:
```bash
curl http://localhost:8000/health
# Expected: {"status":"healthy"}
```

Open the interactive docs: **http://localhost:8000/docs**

---

### 8.9 Start the Streamlit Dashboard

Open a **second terminal window**, activate the virtual environment again, then run:

```bash
# In a new terminal:
source venv/bin/activate          # Linux / macOS
# venv\Scripts\activate           # Windows

streamlit run frontend/dashboard.py --server.port 8501
```

You should see:
```
  You can now view your Streamlit app in your browser.

  Local URL: http://localhost:8501
  Network URL: http://192.168.x.x:8501
```

Your browser should open automatically. If not, go to **http://localhost:8501**

---

### 8.10 Verify Everything is Working

Run through this checklist:

```bash
# 1. API health check
curl http://localhost:8000/health
# Expected: {"status":"healthy"}

# 2. Check KPIs are populated
curl http://localhost:8000/api/analytics/kpis
# Expected: JSON with dau, wau, mau, churn_rate, etc.

# 3. Check experiments loaded
curl http://localhost:8000/api/experiments/
# Expected: JSON array with 3 experiments

# 4. Check ML segment summary
curl http://localhost:8000/api/ml/segment/summary
# Expected: JSON with 4 customer segments
```

All four should return JSON — not errors. If you get connection refused, check that both the API and DB are running.

---

## 9. Using the API

### 9.1 Interactive API Docs (Swagger UI)

The fastest way to explore the API is the built-in Swagger UI:

1. Open **http://localhost:8000/docs** in your browser
2. You will see all endpoints grouped by tag (Events, Analytics, A/B Testing, ML)
3. Click any endpoint → click **"Try it out"** → fill in values → click **"Execute"**
4. The response appears directly on the page

Alternative ReDoc view (read-only but cleaner): **http://localhost:8000/redoc**

---

### 9.2 Track User Events

```bash
# Track a single event
curl -X POST http://localhost:8000/api/events/track \
  -H "Content-Type: application/json" \
  -d '{
    "user_id": "user_0001",
    "event_type": "purchase",
    "properties": {
      "amount": 49.99,
      "currency": "USD",
      "product_id": "prod_007"
    },
    "platform": "web"
  }'

# Expected response:
# {"event_id": "uuid-here", "status": "tracked"}
```

```bash
# Track multiple events in one call (more efficient)
curl -X POST http://localhost:8000/api/events/batch \
  -H "Content-Type: application/json" \
  -d '{
    "events": [
      {"user_id": "user_0001", "event_type": "page_view", "properties": {"page": "/pricing"}},
      {"user_id": "user_0001", "event_type": "add_to_cart", "properties": {"product_id": "prod_007"}},
      {"user_id": "user_0002", "event_type": "signup", "properties": {"source": "google"}}
    ]
  }'

# Expected: {"tracked": 3, "status": "ok"}
```

```bash
# Get recent events for a specific user
curl "http://localhost:8000/api/events/user/user_0001?limit=10"
```

**Supported event types:**
`signup` · `login` · `page_view` · `add_to_cart` · `checkout_start` · `purchase` · `feature_used` · `session_start` · `session_end`

---

### 9.3 View KPIs

```bash
curl http://localhost:8000/api/analytics/kpis
```

Example response:
```json
{
  "dau": 1243,
  "wau": 8712,
  "mau": 31540,
  "stickiness": 3.9,
  "retention_rate_d7": 42.1,
  "retention_rate_d30": 18.3,
  "churn_rate": 6.2,
  "conversion_rate": 4.7,
  "revenue_per_user": 14.85,
  "total_revenue_30d": 468249.0,
  "new_users_today": 87,
  "new_users_7d": 543,
  "generated_at": "2024-03-15T10:30:00"
}
```

```bash
# Daily active user trend for the last 30 days
curl "http://localhost:8000/api/analytics/kpis/trend?days=30"

# Event breakdown for last 7 days
curl "http://localhost:8000/api/analytics/kpis/events?days=7"
```

---

### 9.4 Run a Funnel Analysis

```bash
curl "http://localhost:8000/api/analytics/funnel?\
steps=signup&steps=login&steps=add_to_cart&steps=checkout_start&steps=purchase&\
lookback_days=30"
```

Example response:
```json
{
  "steps": [
    {"step": "signup",         "users": 9823, "conversion_from_top": 100.0, "conversion_from_prev": 100.0},
    {"step": "login",          "users": 7651, "conversion_from_top": 77.9,  "conversion_from_prev": 77.9},
    {"step": "add_to_cart",    "users": 3842, "conversion_from_top": 39.1,  "conversion_from_prev": 50.2},
    {"step": "checkout_start", "users": 2201, "conversion_from_top": 22.4,  "conversion_from_prev": 57.3},
    {"step": "purchase",       "users": 1089, "conversion_from_top": 11.1,  "conversion_from_prev": 49.5}
  ],
  "lookback_days": 30
}
```

---

### 9.5 View Retention Matrix

```bash
curl "http://localhost:8000/api/analytics/retention?cohort_weeks=8"
```

Returns a matrix where each row is a cohort (week users first appeared) and each column is weeks since first event. Values are % of the cohort still active.

---

## 10. Running A/B Experiments — End-to-End

### 10.1 Create an Experiment

```bash
curl -X POST http://localhost:8000/api/experiments/create \
  -H "Content-Type: application/json" \
  -d '{
    "name": "New Checkout Button Colour",
    "description": "Does a red CTA button convert better than the default blue?",
    "variants": [
      {"name": "control_blue",  "weight": 0.5},
      {"name": "treatment_red", "weight": 0.5}
    ],
    "primary_metric": "purchase",
    "baseline_rate": 0.12,
    "minimum_detectable_effect": 0.02,
    "significance_level": 0.05,
    "power": 0.80
  }'
```

Response:
```json
{
  "experiment_id": "a1b2c3d4-...",
  "name": "New Checkout Button Colour",
  "status": "draft",
  "required_sample_size_per_variant": 3842,
  "total_required_sample_size": 7684
}
```

> Save the `experiment_id` — you need it for all subsequent steps.

---

### 10.2 Start the Experiment

```bash
# Replace {id} with your experiment_id from Step 10.1
curl -X POST http://localhost:8000/api/experiments/{id}/start
# Response: {"experiment_id": "...", "status": "running"}
```

---

### 10.3 Assign Users to Variants

```bash
curl -X POST http://localhost:8000/api/experiments/{id}/assign \
  -H "Content-Type: application/json" \
  -d '{"user_id": "user_0001"}'
```

Response:
```json
{
  "experiment_id": "...",
  "user_id": "user_0001",
  "variant": "control_blue",
  "assigned_at": "2024-03-15T10:30:00",
  "is_new": true
}
```

> **Important:** Assignment is deterministic. The same user will always get the same variant,
> regardless of how many times you call this endpoint. This prevents users from seeing
> different variants on different visits.

---

### 10.4 Record Conversions

```bash
curl -X POST http://localhost:8000/api/experiments/{id}/convert \
  -H "Content-Type: application/json" \
  -d '{"user_id": "user_0001", "value": 49.99}'

# Response: {"converted": true, "variant": "control_blue"}
```

---

### 10.5 Read Statistical Results

```bash
curl http://localhost:8000/api/experiments/{id}/results
```

Example response:
```json
{
  "experiment_name": "New Checkout Button Colour",
  "status": "running",
  "variant_stats": {
    "control_blue": {
      "visitors": 1523,
      "conversions": 183,
      "conversion_rate": 0.1202
    },
    "treatment_red": {
      "visitors": 1491,
      "conversions": 224,
      "conversion_rate": 0.1502
    }
  },
  "significance_test": {
    "rate_control": 0.1202,
    "rate_treatment": 0.1502,
    "absolute_diff": 0.03,
    "relative_lift": 0.2496,
    "z_score": 2.81,
    "p_value": 0.0049,
    "is_significant": true,
    "confidence_interval": [0.009, 0.051],
    "confidence_level": 95
  },
  "required_sample_size": 3842
}
```

**How to read this:**
- `p_value: 0.0049` → there is only a 0.49% chance these results are due to random chance → **statistically significant**
- `relative_lift: 0.2496` → the red button converts **25% better** than the blue button
- `confidence_interval: [0.009, 0.051]` → the true improvement is between +0.9% and +5.1% absolute, with 95% confidence

---

### 10.6 Calculate Sample Size Before Starting

Before launching any experiment, calculate how many users you need:

```bash
curl "http://localhost:8000/api/experiments/tools/sample-size?\
baseline_rate=0.12&mde=0.02&alpha=0.05&power=0.80"
```

Response:
```json
{
  "sample_size_per_variant": 3842,
  "total_sample_size": 7684,
  "baseline_rate": 0.12,
  "minimum_detectable_effect": 0.02,
  "significance_level": 0.05,
  "statistical_power": 0.8
}
```

**Parameter guide:**
| Parameter | Meaning | Typical value |
|---|---|---|
| `baseline_rate` | Current conversion rate | e.g. 0.12 = 12% |
| `mde` | Smallest lift you care about detecting | e.g. 0.02 = 2 percentage points |
| `alpha` | False positive rate (significance level) | 0.05 |
| `power` | Probability of detecting a true effect | 0.80 |

---

## 11. Machine Learning Features

### 11.1 Churn Prediction

First, train the models (happens automatically on first prediction, or call explicitly):

```bash
curl -X POST http://localhost:8000/api/ml/churn/train
```

Response:
```json
{
  "status": "trained",
  "training_size": 1600,
  "metrics": {
    "logistic_regression": {"auc_roc": 0.782},
    "random_forest":       {"auc_roc": 0.851},
    "xgboost":             {"auc_roc": 0.884}
  }
}
```

Predict churn for a user (provide their behavioural features):

```bash
curl -X POST http://localhost:8000/api/ml/churn/predict \
  -H "Content-Type: application/json" \
  -d '{
    "days_since_last_event": 45,
    "event_count_30d": 2,
    "purchase_count_90d": 0,
    "session_count_7d": 1,
    "avg_daily_events": 0.1,
    "model": "xgboost"
  }'
```

Response:
```json
{
  "churn_probability": 0.8231,
  "risk_level": "high",
  "model_used": "xgboost",
  "features": {
    "days_since_last_event": 45,
    "event_count_30d": 2,
    ...
  }
}
```

**Risk levels:** `low` (< 40%) · `medium` (40–70%) · `high` (> 70%)

**Available models:** `xgboost` (best) · `random_forest` · `logistic_regression`

---

### 11.2 Customer Segmentation

```bash
# Get segment summary (uses built-in demo data)
curl http://localhost:8000/api/ml/segment/summary
```

```bash
# Segment your own users by providing RFM data
curl -X POST http://localhost:8000/api/ml/segment \
  -H "Content-Type: application/json" \
  -d '{
    "users": [
      {"user_id": "u1", "recency_days": 2,  "frequency": 85, "monetary": 720},
      {"user_id": "u2", "recency_days": 55, "frequency": 3,  "monetary": 25},
      {"user_id": "u3", "recency_days": 1,  "frequency": 4,  "monetary": 15}
    ]
  }'
```

Response:
```json
{
  "segmented_users": [
    {"user_id": "u1", "recency_days": 2,  "frequency": 85, "monetary": 720, "segment_name": "Power Users"},
    {"user_id": "u2", "recency_days": 55, "frequency": 3,  "monetary": 25,  "segment_name": "At-Risk Users"},
    {"user_id": "u3", "recency_days": 1,  "frequency": 4,  "monetary": 15,  "segment_name": "New Users"}
  ]
}
```

---

## 12. KPIs & Metrics Reference

| KPI | Formula | Refresh Cadence |
|---|---|---|
| **DAU** | Distinct users with ≥1 event in last 24h | Real-time |
| **WAU** | Distinct users with ≥1 event in last 7 days | Real-time |
| **MAU** | Distinct users with ≥1 event in last 30 days | Real-time |
| **Stickiness** | DAU ÷ MAU × 100 | Real-time |
| **D7 Retention** | % of day-0 cohort active on day 7 | Daily |
| **D30 Retention** | % of day-0 cohort active on day 30 | Daily |
| **Churn Rate** | Churned ÷ (Active + Churned) × 100 | Monthly |
| **Conversion Rate** | Purchasers ÷ Unique Visitors × 100 | Real-time |
| **Revenue / User** | Total Revenue ÷ MAU | Daily |
| **Total Revenue** | Sum of `properties.amount` from purchase events | Real-time |

---

## 13. Running the Test Suite

```bash
# Make sure your virtual environment is active
source venv/bin/activate

# Run all tests with verbose output
pytest tests/ -v

# Run with coverage report (HTML)
pytest tests/ --cov=backend --cov-report=html
open htmlcov/index.html     # macOS
xdg-open htmlcov/index.html # Linux

# Run individual test files
pytest tests/test_analytics.py -v   # Stats + analytics engine
pytest tests/test_ab_testing.py -v  # Variant assignment + z-test
pytest tests/test_api.py -v         # All FastAPI endpoints
```

> The API tests use an in-memory SQLite database — no PostgreSQL required for testing.

Expected output (all tests passing):
```
tests/test_analytics.py::TestStatisticalFunctions::test_z_test_significant PASSED
tests/test_analytics.py::TestStatisticalFunctions::test_z_test_not_significant PASSED
...
tests/test_api.py::TestExperiments::test_create_experiment PASSED
...
========================= 40 passed in 12.34s =========================
```

---

## 14. Docker Reference Commands

```bash
# Start all services (builds images if not already built)
docker compose -f docker/docker-compose.yml up --build

# Start in background (detached mode)
docker compose -f docker/docker-compose.yml up -d

# View live logs from all services
docker compose -f docker/docker-compose.yml logs -f

# View logs from a specific service
docker compose -f docker/docker-compose.yml logs -f analytics_backend

# Restart a single service without rebuilding
docker compose -f docker/docker-compose.yml restart analytics_backend

# Run a command inside a running container
docker exec analytics_backend python backend/utils/seed_data.py
docker exec -it analytics_db psql -U analytics_user -d analytics_db

# Stop all services (data is preserved in the postgres_data volume)
docker compose -f docker/docker-compose.yml down

# Stop AND delete all data volumes (complete reset)
docker compose -f docker/docker-compose.yml down -v

# Rebuild images after code changes
docker compose -f docker/docker-compose.yml up --build --force-recreate
```

---

## 15. CI/CD Pipeline

The `.github/workflows/ci.yml` file runs automatically on every `git push`:

```
Push to GitHub
     |
     v
1. LINT (flake8 + black)
     |  Fails? --> Fix code style, push again
     v
2. TEST (pytest with PostgreSQL service)
     |  Fails? --> Fix failing tests, push again
     v
3. DOCKER BUILD (verify images build cleanly)
     |
     v
4. DEPLOY (main branch only)
     |
     v
   Done ✅
```

To enable this, push your code to GitHub:
```bash
git init
git add .
git commit -m "Initial commit"
git remote add origin https://github.com/your-username/analytics-platform.git
git push -u origin main
```

The Actions tab on GitHub will show each run with pass/fail status per step.

---

## 16. Troubleshooting

### ❌ `connection refused` on port 5432
**Problem:** PostgreSQL is not running.
```bash
# Linux
sudo systemctl start postgresql
sudo systemctl status postgresql

# macOS
brew services start postgresql@15

# Windows — open Services and start postgresql-x64-15
```

### ❌ `FATAL: role "analytics_user" does not exist`
**Problem:** The DB user was not created.
```bash
sudo -u postgres psql -c "CREATE USER analytics_user WITH PASSWORD 'analytics_pass';"
sudo -u postgres psql -c "CREATE DATABASE analytics_db OWNER analytics_user;"
```

### ❌ `ModuleNotFoundError: No module named 'fastapi'`
**Problem:** Virtual environment is not activated.
```bash
source venv/bin/activate   # Linux / macOS
venv\Scripts\activate      # Windows
```

### ❌ Port 8000 or 8501 already in use
**Problem:** Another process is using the port.
```bash
# Find and kill the process using port 8000
lsof -i :8000        # Linux / macOS
kill -9 <PID>

# Windows
netstat -ano | findstr :8000
taskkill /PID <PID> /F

# Or change the port
uvicorn backend.main:app --port 8001
streamlit run frontend/dashboard.py --server.port 8502
```

### ❌ Dashboard shows "🔴 API Unreachable"
**Problem:** The FastAPI backend is not running, or is on a different port.
1. Check that uvicorn is running: `curl http://localhost:8000/health`
2. Check `.env` file has `API_BASE_URL=http://localhost:8000`
3. Restart Streamlit after editing `.env`

### ❌ Docker `permission denied` on Linux
```bash
sudo usermod -aG docker $USER
newgrp docker
# Log out and log back in
```

### ❌ `XGBoostError` or `sklearn` import error
```bash
pip install --upgrade xgboost scikit-learn
```

### ❌ Empty dashboard / no data
Run the seed script:
```bash
python backend/utils/seed_data.py
# OR for Docker:
docker exec analytics_backend python backend/utils/seed_data.py
```

---

## 17. Future Roadmap

| Feature | Description | Priority |
|---|---|---|
| **Bayesian A/B Testing** | Sequential testing with early stopping via Thompson Sampling | High |
| **Real-Time Streaming** | Apache Kafka pipeline for sub-second event ingestion | High |
| **Automated Monitoring** | Alerts when metrics drop below thresholds (PagerDuty / Slack) | Medium |
| **Multi-Armed Bandits** | Dynamic traffic allocation to winning variants | Medium |
| **Feature Flags** | Gradual rollout infrastructure with kill-switch support | Medium |
| **Causal Inference** | Difference-in-differences and propensity score matching | Low |
| **Multi-Variant Tests** | Support for 3+ variants with Bonferroni correction | Low |

---

## License

MIT License — free to use, modify, and distribute.

---

*Built with FastAPI · PostgreSQL · Streamlit · SciPy · XGBoost*
