# Numbers for the admin dashboard and the security dashboard.
# Everything is counted from the real database tables (nothing is fake).

from datetime import timedelta

from sqlalchemy import func

from app.models import Student, Room, Complaint, SecurityEvent, AuditLog, User
from app.constants import CATEGORIES
from app.utils import now_utc

EVENT_TYPES = ["failed_login", "rate_limited", "suspicious_prompt",
               "unauthorized_access", "pii_detected", "output_blocked"]

EVENT_LABELS = {
    "failed_login": "Failed logins",
    "rate_limited": "Rate-limit events",
    "suspicious_prompt": "Suspicious prompts",
    "unauthorized_access": "Blocked unauthorized requests",
    "pii_detected": "PII detections",
    "output_blocked": "AI answers blocked",
}


def admin_stats(db):
    rooms = db.query(Room).all()
    by_category = {}
    for category in CATEGORIES:
        count = db.query(Complaint).filter(Complaint.category == category).count()
        if count > 0:
            by_category[category] = count
    return {
        "total_students": db.query(Student).count(),
        "total_rooms": len(rooms),
        "occupied_rooms": sum(1 for r in rooms if r.occupied > 0),
        "pending_complaints": db.query(Complaint).filter(Complaint.status == "Pending").count(),
        "complaints_by_category": by_category,
    }


def recent_activity(db, limit=8):
    # mixes the newest complaints and the newest admin actions
    items = []
    for c in db.query(Complaint).order_by(Complaint.created_at.desc()).limit(5).all():
        items.append({"text": c.student.user.full_name + " raised a complaint (" + c.category + ")",
                      "time": c.created_at, "color": "#e8a020"})
    for a in db.query(AuditLog).order_by(AuditLog.created_at.desc()).limit(5).all():
        items.append({"text": a.actor_name + ": " + a.action.replace("_", " ") + " " + a.target,
                      "time": a.created_at, "color": "#2563eb"})
    items.sort(key=lambda item: item["time"], reverse=True)
    return items[:limit]


def security_summary(db):
    # counts of every event type: all time and the last 24 hours
    since = now_utc() - timedelta(hours=24)
    rows = []
    for event_type in EVENT_TYPES:
        total = db.query(SecurityEvent).filter(SecurityEvent.event_type == event_type).count()
        last_day = db.query(SecurityEvent).filter(SecurityEvent.event_type == event_type,
                                                  SecurityEvent.created_at >= since).count()
        rows.append({"event_type": event_type, "label": EVENT_LABELS[event_type],
                     "total": total, "last_24h": last_day})
    return rows


def recent_events(db, event_type="", limit=100):
    query = db.query(SecurityEvent)
    if event_type:
        query = query.filter(SecurityEvent.event_type == event_type)
    events = query.order_by(SecurityEvent.created_at.desc(), SecurityEvent.id.desc()).limit(limit).all()

    # look up user names in one query
    ids = {e.user_id for e in events if e.user_id}
    names = {}
    if ids:
        names = {u.id: u.full_name for u in db.query(User).filter(User.id.in_(ids)).all()}

    return [{
        "id": e.id, "event_type": e.event_type, "severity": e.severity,
        "user_name": names.get(e.user_id), "ip": e.ip or "", "detail": e.detail or "",
        "risk_score": e.risk_score, "created_at": e.created_at,
    } for e in events]


def recent_audit(db, limit=30):
    return db.query(AuditLog).order_by(AuditLog.created_at.desc(), AuditLog.id.desc()).limit(limit).all()
