from typing import Optional, List, Dict, Any
from fastapi import APIRouter, Depends
from pydantic import BaseModel
from sqlalchemy.orm import Session
from backend.database import get_db
from backend.services.churn_predictor import get_predictor
from backend.services.segmentation import get_segmentation_service

router = APIRouter(prefix="/api/ml", tags=["Machine Learning"])

class ChurnFeaturesRequest(BaseModel):
    days_since_last_event: float
    event_count_30d: float
    purchase_count_90d: float
    session_count_7d: float
    avg_daily_events: float
    model: Optional[str] = "xgboost"

class BatchChurnRequest(BaseModel):
    users: List[ChurnFeaturesRequest]

class UserRFMRequest(BaseModel):
    user_id: str
    recency_days: float
    frequency: float
    monetary: float

class SegmentRequest(BaseModel):
    users: List[UserRFMRequest]

@router.post("/churn/predict")
def predict_churn(payload: ChurnFeaturesRequest):
    predictor = get_predictor()
    features = payload.dict(exclude={"model"})
    return predictor.predict(features, model_name=payload.model)

@router.post("/churn/predict/batch")
def predict_churn_batch(payload: BatchChurnRequest):
    predictor = get_predictor()
    results = [predictor.predict(u.dict(exclude={"model"}), model_name=u.model) for u in payload.users]
    return {"predictions": results, "count": len(results)}

@router.post("/churn/train")
def train_churn(db: Session = Depends(get_db)):
    predictor = get_predictor()
    try:
        return predictor.train(db_session=db)
    except Exception:
        return predictor.train()

@router.get("/churn/model-metrics")
def model_metrics():
    predictor = get_predictor()
    if not predictor.is_trained:
        predictor.train()
    return {"models": {name: {"trained": True, "model_type": type(m).__name__} for name, m in predictor.models.items()}, "features": predictor.FEATURE_COLS}

@router.post("/segment")
def segment_users(payload: SegmentRequest):
    svc = get_segmentation_service()
    return {"segmented_users": svc.segment_users([u.dict() for u in payload.users])}

@router.get("/segment/summary")
def segment_summary():
    return get_segmentation_service().get_segment_summary()
