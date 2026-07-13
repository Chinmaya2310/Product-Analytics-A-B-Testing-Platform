from sqlalchemy import Column, String, DateTime, JSON, Float, Integer, Boolean, ForeignKey
from sqlalchemy.sql import func
from backend.database import Base


class Experiment(Base):
    __tablename__ = "experiments"

    id = Column(String, primary_key=True, index=True)
    name = Column(String, nullable=False)
    description = Column(String, nullable=True)
    status = Column(String, default="draft")
    primary_metric = Column(String, nullable=False)
    variants = Column(JSON, default=[])
    significance_level = Column(Float, default=0.05)
    power = Column(Float, default=0.8)
    minimum_detectable_effect = Column(Float, default=0.02)
    required_sample_size = Column(Integer, nullable=True)
    started_at = Column(DateTime(timezone=True), nullable=True)
    ended_at = Column(DateTime(timezone=True), nullable=True)
    created_at = Column(DateTime(timezone=True), server_default=func.now())


class ExperimentAssignment(Base):
    __tablename__ = "experiment_assignments"

    id = Column(String, primary_key=True, index=True)
    experiment_id = Column(String, ForeignKey("experiments.id"), index=True)
    user_id = Column(String, index=True)
    variant = Column(String, nullable=False)
    assigned_at = Column(DateTime(timezone=True), server_default=func.now())
    converted = Column(Boolean, default=False)
    converted_at = Column(DateTime(timezone=True), nullable=True)
    conversion_value = Column(Float, nullable=True)
