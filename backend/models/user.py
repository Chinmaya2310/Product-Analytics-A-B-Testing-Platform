from sqlalchemy import Column, String, DateTime, Boolean, Float, Integer
from sqlalchemy.sql import func
from backend.database import Base


class User(Base):
    __tablename__ = "users"

    id = Column(String, primary_key=True, index=True)
    email = Column(String, unique=True, nullable=True)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    country = Column(String, nullable=True)
    acquisition_channel = Column(String, nullable=True)
    plan = Column(String, default="free")
    is_active = Column(Boolean, default=True)
    lifetime_value = Column(Float, default=0.0)
    session_count = Column(Integer, default=0)
