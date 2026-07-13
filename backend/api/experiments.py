import uuid
from datetime import datetime
from typing import List, Optional
from fastapi import APIRouter, Depends, HTTPException, Query
from pydantic import BaseModel, Field
from sqlalchemy.orm import Session
from backend.database import get_db
from backend.models.experiment import Experiment
from backend.core.ab_engine import ABTestingEngine
from backend.core.stats import calculate_sample_size

router = APIRouter(prefix="/api/experiments", tags=["A/B Testing"])
ab = ABTestingEngine()

class VariantSpec(BaseModel):
    name: str
    weight: float = Field(0.5, ge=0.0, le=1.0)

class CreateExperimentRequest(BaseModel):
    name: str
    description: Optional[str] = None
    variants: List[VariantSpec]
    primary_metric: str = "conversion"
    significance_level: float = Field(0.05, ge=0.001, le=0.1)
    power: float = Field(0.80, ge=0.5, le=0.99)
    minimum_detectable_effect: float = Field(0.02, ge=0.001, le=0.5)
    baseline_rate: float = Field(0.1, ge=0.001, le=0.99)

class AssignRequest(BaseModel):
    user_id: str

class ConversionRequest(BaseModel):
    user_id: str
    value: Optional[float] = None

@router.post("/create")
def create_experiment(payload: CreateExperimentRequest, db: Session = Depends(get_db)):
    total_weight = sum(v.weight for v in payload.variants)
    if abs(total_weight - 1.0) > 0.01:
        raise HTTPException(400, f"Variant weights must sum to 1.0 (got {total_weight:.2f})")
    required_n = calculate_sample_size(payload.baseline_rate, payload.minimum_detectable_effect, payload.significance_level, payload.power)
    experiment = Experiment(id=str(uuid.uuid4()), name=payload.name, description=payload.description,
        variants=[v.dict() for v in payload.variants], primary_metric=payload.primary_metric,
        significance_level=payload.significance_level, power=payload.power,
        minimum_detectable_effect=payload.minimum_detectable_effect, required_sample_size=required_n, status="draft")
    db.add(experiment)
    db.commit()
    return {"experiment_id": experiment.id, "name": experiment.name, "status": experiment.status,
            "required_sample_size_per_variant": required_n, "total_required_sample_size": required_n * len(payload.variants)}

@router.post("/{experiment_id}/start")
def start_experiment(experiment_id: str, db: Session = Depends(get_db)):
    exp = db.query(Experiment).filter(Experiment.id == experiment_id).first()
    if not exp: raise HTTPException(404, "Experiment not found")
    exp.status = "running"; exp.started_at = datetime.utcnow(); db.commit()
    return {"experiment_id": experiment_id, "status": "running"}

@router.post("/{experiment_id}/stop")
def stop_experiment(experiment_id: str, db: Session = Depends(get_db)):
    exp = db.query(Experiment).filter(Experiment.id == experiment_id).first()
    if not exp: raise HTTPException(404, "Experiment not found")
    exp.status = "completed"; exp.ended_at = datetime.utcnow(); db.commit()
    return {"experiment_id": experiment_id, "status": "completed"}

@router.post("/{experiment_id}/assign")
def assign_variant(experiment_id: str, payload: AssignRequest, db: Session = Depends(get_db)):
    result = ab.assign_variant(db, experiment_id, payload.user_id)
    if "error" in result: raise HTTPException(400, result["error"])
    return result

@router.post("/{experiment_id}/convert")
def record_conversion(experiment_id: str, payload: ConversionRequest, db: Session = Depends(get_db)):
    result = ab.record_conversion(db, experiment_id, payload.user_id, payload.value)
    if "error" in result: raise HTTPException(400, result["error"])
    return result

@router.get("/{experiment_id}/results")
def get_results(experiment_id: str, db: Session = Depends(get_db)):
    result = ab.get_results(db, experiment_id)
    if "error" in result: raise HTTPException(404, result["error"])
    return result

@router.get("/tools/sample-size")
def sample_size(baseline_rate: float = Query(...), mde: float = Query(...), alpha: float = Query(0.05), power: float = Query(0.80)):
    return ab.get_required_sample_size(baseline_rate, mde, alpha, power)

@router.get("/{experiment_id}")
def get_experiment(experiment_id: str, db: Session = Depends(get_db)):
    exp = db.query(Experiment).filter(Experiment.id == experiment_id).first()
    if not exp: raise HTTPException(404, "Experiment not found")
    return {"id": exp.id, "name": exp.name, "description": exp.description, "status": exp.status,
            "variants": exp.variants, "primary_metric": exp.primary_metric,
            "required_sample_size": exp.required_sample_size,
            "started_at": exp.started_at.isoformat() if exp.started_at else None,
            "ended_at": exp.ended_at.isoformat() if exp.ended_at else None,
            "created_at": exp.created_at.isoformat()}

@router.get("/")
def list_experiments(status: Optional[str] = Query(None), db: Session = Depends(get_db)):
    q = db.query(Experiment)
    if status: q = q.filter(Experiment.status == status)
    exps = q.order_by(Experiment.created_at.desc()).all()
    return [{"id": e.id, "name": e.name, "status": e.status, "primary_metric": e.primary_metric, "created_at": e.created_at.isoformat()} for e in exps]
