# small helper functions used by several test files

from app.database import SessionLocal
from app.models import SecurityEvent


def count_events(event_type=None):
    db = SessionLocal()
    try:
        query = db.query(SecurityEvent)
        if event_type:
            query = query.filter(SecurityEvent.event_type == event_type)
        return query.count()
    finally:
        db.close()


def get_events(event_type):
    db = SessionLocal()
    try:
        rows = db.query(SecurityEvent).filter(SecurityEvent.event_type == event_type).all()
        # copy what we need before the session closes
        return [{"detail": r.detail, "ip": r.ip, "user_id": r.user_id, "risk_score": r.risk_score,
                 "severity": r.severity} for r in rows]
    finally:
        db.close()
