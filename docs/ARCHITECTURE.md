# System Architecture

## Overview

The platform follows a layered architecture separating ingestion, storage, computation, and presentation.

```
┌─────────────────────────────────────────────────────────────┐
│                      Client Layer                            │
│   Web App / Mobile App / SDK / Direct API calls             │
└──────────────────────────┬──────────────────────────────────┘
                           │ HTTP
┌──────────────────────────▼──────────────────────────────────┐
│                    FastAPI Layer                             │
│  /api/events  /api/analytics  /api/experiments  /api/ml     │
└────────────┬──────────────────────────────────┬─────────────┘
             │ SQLAlchemy ORM                    │
┌────────────▼──────────────────┐  ┌────────────▼─────────────┐
│       PostgreSQL 15            │  │    Core Engine Layer      │
│  - events                     │  │  - AnalyticsEngine        │
│  - users                      │  │  - ABTestingEngine        │
│  - experiments                │  │  - KPIEngine              │
│  - experiment_assignments     │  │  - stats.py               │
└───────────────────────────────┘  └────────────┬─────────────┘
                                               │
                                   ┌────────────▼─────────────┐
                                   │     Service Layer         │
                                   │  - ChurnPredictor         │
                                   │  - SegmentationService    │
                                   └────────────┬─────────────┘
                                               │
┌──────────────────────────────────────────────▼─────────────┐
│                   Streamlit Dashboard                        │
│   Overview  |  Funnels  |  Retention  |  A/B  |  ML        │
└─────────────────────────────────────────────────────────────┘
```

## Key Design Decisions

### Deterministic A/B Assignment
No separate assignment table lookup is needed to determine a user's variant. The hash of `experiment_id:user_id` uniquely determines the bucket. The DB record is written only for conversion tracking.

### SQLAlchemy + Raw SQL
ORM is used for model definitions and simple queries. Complex analytical queries (retention matrix, cohort analysis) use raw SQL via `text()` for performance and readability.

### Modular Engines
Each domain (analytics, A/B, KPIs, ML) lives in its own engine class with no cross-dependencies, making testing and replacement straightforward.

### Fallback Mock Data
All analytical endpoints return mock data when the DB is empty, allowing the dashboard to be demoed without seeding.
