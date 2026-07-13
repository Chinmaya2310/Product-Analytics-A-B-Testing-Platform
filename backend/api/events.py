import uuid
from datetime import datetime
from typing import Optional, Dict, Any
from fastapi import APIRouter, Depends
from pydantic import BaseModel
from sqlalchemy.orm import Session
from backend.database import get_db
from backend.models.event import Event

router = APIRouter(prefix="/api/events", tags=["Events"])

class TrackEventRequest(BaseModel):
    user_id: str
    event_type: str
    properties: Optional[Dict[str, Any]] = {}
    timestamp: Optional[datetime] = None
    session_id: Optional[str] = None
    platform: Optional[str] = "web"

class BatchTrackRequest(BaseModel):
    events: list[TrackEventRequest]

@router.post("/track")
def track_event(payload: TrackEventRequest, db: Session = Depends(get_db)):
    event = Event(id=str(uuid.uuid4()), user_id=payload.user_id, event_type=payload.event_type,
                  properties=payload.properties or {}, timestamp=payload.timestamp or datetime.utcnow(),
                  session_id=payload.session_id, platform=payload.platform)
    db.add(event)
    db.commit()
    return {"event_id": event.id, "status": "tracked"}

@router.post("/batch")
def batch_track(payload: BatchTrackRequest, db: Session = Depends(get_db)):
    events = [Event(id=str(uuid.uuid4()), user_id=e.user_id, event_type=e.event_type,
                    properties=e.properties or {}, timestamp=e.timestamp or datetime.utcnow(),
                    session_id=e.session_id, platform=e.platform) for e in payload.events]
    db.bulk_save_objects(events)
    db.commit()
    return {"tracked": len(events), "status": "ok"}

@router.get("/user/{user_id}")
def get_user_events(user_id: str, limit: int = 50, event_type: Optional[str] = None, db: Session = Depends(get_db)):
    q = db.query(Event).filter(Event.user_id == user_id)
    if event_type:
        q = q.filter(Event.event_type == event_type)
    events = q.order_by(Event.timestamp.desc()).limit(limit).all()
    return {"user_id": user_id, "events": [{"id": e.id, "event_type": e.event_type, "properties": e.properties, "timestamp": e.timestamp.isoformat(), "platform": e.platform} for e in events]}
