from typing import List
from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session
from backend.database import get_db
from backend.core.analytics_engine import AnalyticsEngine
from backend.core.kpi_engine import KPIEngine

router = APIRouter(prefix="/api/analytics", tags=["Analytics"])
analytics = AnalyticsEngine()
kpi = KPIEngine()

@router.get("/kpis")
def get_kpis(db: Session = Depends(get_db)):
    return kpi.get_all_kpis(db)

@router.get("/kpis/trend")
def get_dau_trend(days: int = Query(30, ge=1, le=90), db: Session = Depends(get_db)):
    return {"trend": kpi.get_daily_active_trend(db, days=days), "days": days}

@router.get("/kpis/events")
def get_event_breakdown(days: int = Query(7, ge=1, le=30), db: Session = Depends(get_db)):
    return kpi.get_event_breakdown(db, days=days)

@router.get("/retention")
def get_retention(cohort_weeks: int = Query(8, ge=2, le=26), db: Session = Depends(get_db)):
    return analytics.get_retention_matrix(db, cohort_weeks=cohort_weeks)

@router.get("/funnel")
def get_funnel(steps: List[str] = Query(default=["signup","login","add_to_cart","checkout_start","purchase"]), lookback_days: int = Query(30, ge=1, le=90), db: Session = Depends(get_db)):
    return analytics.get_funnel(db, steps=steps, lookback_days=lookback_days)

@router.get("/cohorts/revenue")
def get_cohort_revenue(cohorts: int = Query(6, ge=1, le=12), db: Session = Depends(get_db)):
    return analytics.get_cohort_revenue(db, cohorts=cohorts)
