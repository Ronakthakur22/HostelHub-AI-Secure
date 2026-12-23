# Admin: dashboard numbers and the security monitoring data

from typing import List

from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session

from app.database import get_db
from app.schemas.hostel import EventOut
from app.security.dependencies import require_admin
from app.services import stats

router = APIRouter(prefix="/api/admin", tags=["Admin - Dashboard & Security"])


@router.get("/stats")
def dashboard_stats(db: Session = Depends(get_db), admin=Depends(require_admin)):
    return stats.admin_stats(db)


@router.get("/security/summary")
def summary(db: Session = Depends(get_db), admin=Depends(require_admin)):
    return stats.security_summary(db)


@router.get("/security/events", response_model=List[EventOut])
def events(type: str = "", limit: int = Query(100, ge=1, le=500),
           db: Session = Depends(get_db), admin=Depends(require_admin)):
    return stats.recent_events(db, event_type=type, limit=limit)


@router.get("/security/audit")
def audit(limit: int = Query(30, ge=1, le=200), db: Session = Depends(get_db),
          admin=Depends(require_admin)):
    rows = stats.recent_audit(db, limit)
    return [{"actor": r.actor_name, "action": r.action, "target": r.target,
             "created_at": r.created_at} for r in rows]
