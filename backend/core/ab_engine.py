"""A/B Testing Engine - variant assignment, conversion tracking, statistical analysis."""
import hashlib
import uuid
from datetime import datetime
from typing import Dict, Any, Optional
from sqlalchemy.orm import Session
from sqlalchemy import text

from backend.core.stats import two_proportion_z_test, calculate_sample_size
from backend.models.experiment import Experiment, ExperimentAssignment


class ABTestingEngine:

    def assign_variant(self, db: Session, experiment_id: str, user_id: str) -> Dict[str, Any]:
        experiment = db.query(Experiment).filter(Experiment.id == experiment_id).first()
        if not experiment:
            return {"error": "Experiment not found"}
        if experiment.status != "running":
            return {"error": f"Experiment is not running (status={experiment.status})"}

        existing = (db.query(ExperimentAssignment)
            .filter(ExperimentAssignment.experiment_id == experiment_id, ExperimentAssignment.user_id == user_id)
            .first())
        if existing:
            return {"experiment_id": experiment_id, "user_id": user_id, "variant": existing.variant,
                    "assigned_at": existing.assigned_at.isoformat(), "is_new": False}

        hash_input = f"{experiment_id}:{user_id}"
        hash_int = int(hashlib.md5(hash_input.encode()).hexdigest(), 16)
        bucket = (hash_int % 10000) / 10000.0
        variant_name = self._bucket_to_variant(bucket, experiment.variants)

        assignment = ExperimentAssignment(
            id=str(uuid.uuid4()), experiment_id=experiment_id, user_id=user_id,
            variant=variant_name, assigned_at=datetime.utcnow())
        db.add(assignment)
        db.commit()
        return {"experiment_id": experiment_id, "user_id": user_id, "variant": variant_name,
                "assigned_at": assignment.assigned_at.isoformat(), "is_new": True}

    def _bucket_to_variant(self, bucket: float, variants: list) -> str:
        cumulative = 0.0
        for v in variants:
            cumulative += v.get("weight", 0)
            if bucket < cumulative:
                return v["name"]
        return variants[-1]["name"]

    def record_conversion(self, db: Session, experiment_id: str, user_id: str, conversion_value: Optional[float] = None) -> Dict[str, Any]:
        assignment = (db.query(ExperimentAssignment)
            .filter(ExperimentAssignment.experiment_id == experiment_id,
                    ExperimentAssignment.user_id == user_id,
                    ExperimentAssignment.converted == False)  # noqa: E712
            .first())
        if not assignment:
            return {"error": "No active assignment found for this user in this experiment"}
        assignment.converted = True
        assignment.converted_at = datetime.utcnow()
        assignment.conversion_value = conversion_value
        db.commit()
        return {"experiment_id": experiment_id, "user_id": user_id, "variant": assignment.variant, "converted": True}

    def get_results(self, db: Session, experiment_id: str) -> Dict[str, Any]:
        experiment = db.query(Experiment).filter(Experiment.id == experiment_id).first()
        if not experiment:
            return {"error": "Experiment not found"}
        q = text("""
            SELECT variant, COUNT(*) AS visitors, SUM(CASE WHEN converted THEN 1 ELSE 0 END) AS conversions
            FROM experiment_assignments WHERE experiment_id = :exp_id GROUP BY variant
        """)
        rows = db.execute(q, {"exp_id": experiment_id}).fetchall()
        variant_stats = {}
        for row in rows:
            variant, visitors, conversions = row
            rate = conversions / visitors if visitors > 0 else 0.0
            variant_stats[variant] = {"visitors": visitors, "conversions": conversions, "conversion_rate": round(rate, 4)}

        variants = experiment.variants or []
        control_name = variants[0]["name"] if variants else "control"
        treatment_name = variants[1]["name"] if len(variants) > 1 else None
        significance_result = {}
        if treatment_name and control_name in variant_stats and treatment_name in variant_stats:
            ctrl = variant_stats[control_name]
            treat = variant_stats[treatment_name]
            significance_result = two_proportion_z_test(ctrl["conversions"], ctrl["visitors"], treat["conversions"], treat["visitors"], alpha=experiment.significance_level)

        return {"experiment_id": experiment_id, "experiment_name": experiment.name, "status": experiment.status,
                "variant_stats": variant_stats, "significance_test": significance_result,
                "required_sample_size": experiment.required_sample_size}

    def get_required_sample_size(self, baseline_rate, mde, alpha=0.05, power=0.80) -> Dict[str, Any]:
        n = calculate_sample_size(baseline_rate, mde, alpha, power)
        return {"sample_size_per_variant": n, "total_sample_size": n * 2,
                "baseline_rate": baseline_rate, "minimum_detectable_effect": mde,
                "significance_level": alpha, "statistical_power": power}
