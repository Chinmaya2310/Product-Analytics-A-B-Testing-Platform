from sqlalchemy import Column, String, DateTime, JSON, Index
from sqlalchemy.sql import func
from backend.database import Base


class Event(Base):
    __tablename__ = "events"

    id = Column(String, primary_key=True, index=True)
    user_id = Column(String, index=True, nullable=False)
    event_type = Column(String, index=True, nullable=False)
    properties = Column(JSON, default={})
    timestamp = Column(DateTime(timezone=True), server_default=func.now(), index=True)
    session_id = Column(String, nullable=True)
    platform = Column(String, nullable=True)

    __table_args__ = (
        Index("ix_events_user_type", "user_id", "event_type"),
        Index("ix_events_timestamp_type", "timestamp", "event_type"),
    )
