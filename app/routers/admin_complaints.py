# Admin: look at all complaints, change status, write a response

from typing import List

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.database import get_db
from app.models import Complaint
from app.schemas.hostel import ComplaintUpdate, ComplaintOut
from app.security.dependencies import require_admin
from app.services.events import log_audit
from app.services.queries import find_complaints, complaint_to_dict
from app.utils import now_utc

router = APIRouter(prefix="/api/admin/complaints", tags=["Admin - Complaints"])


@router.get("", response_model=List[ComplaintOut])
def list_complaints(status: str = "", priority: str = "", category: str = "", q: str = "",
                    db: Session = Depends(get_db), admin=Depends(require_admin)):
    rows = find_complaints(db, status=status, priority=priority, category=category, q=q)
    return [complaint_to_dict(c) for c in rows]


@router.put("/{complaint_id}", response_model=ComplaintOut)
def update_complaint(complaint_id: int, data: ComplaintUpdate, db: Session = Depends(get_db),
                     admin=Depends(require_admin)):
    complaint = db.get(Complaint, complaint_id)
    if complaint is None:
        raise HTTPException(status_code=404, detail="Complaint not found")
    if data.status is None and data.admin_response is None:
        raise HTTPException(status_code=400, detail="Nothing to update")

    if data.status is not None:
        complaint.status = data.status
        if data.status == "Resolved":
            complaint.resolved_at = now_utc()
        else:
            complaint.resolved_at = None
    if data.admin_response is not None:
        complaint.admin_response = data.admin_response
    complaint.updated_at = now_utc()

    log_audit(db, admin, "updated complaint", complaint.code)
    db.commit()
    return complaint_to_dict(complaint)
