# API routes for students (and a few shared ones)
# Rule: a student can only ever read their OWN data. The student id comes from
# the login session, never from something the user typed.

from typing import List

from fastapi import APIRouter, Depends, HTTPException, Request
from sqlalchemy.orm import Session

from app.config import settings
from app.database import get_db
from app.models import Complaint, Student
from app.schemas.hostel import ComplaintCreate, ComplaintOut, NoticeOut, MessOut, StudentOut
from app.security.dependencies import require_user, require_student
from app.security.rate_limit import complaint_limiter
from app.services.events import log_security_event
from app.services.queries import (find_complaints, complaint_to_dict, visible_notices,
                                  notice_to_dict, get_mess_menu, mess_to_dict)
from app.services.room_service import room_to_dict
from app.services.student_service import student_to_dict
from app.utils import now_utc

router = APIRouter(prefix="/api", tags=["Student"])


@router.get("/student/me")
def my_profile(user=Depends(require_student)):
    student = user.student
    data = student_to_dict(student)
    data["room_details"] = room_to_dict(student.room) if student.room else None
    return data


@router.get("/students/{student_id}", response_model=StudentOut)
def get_student(student_id: int, request: Request, db: Session = Depends(get_db),
                user=Depends(require_user)):
    # students may only read their own record. Admins may read any record.
    if user.role != "admin":
        if user.student is None or user.student.id != student_id:
            log_security_event(db, "unauthorized_access", request=request, user=user,
                               detail="tried to read another student's profile (id " + str(student_id) + ")")
            raise HTTPException(status_code=403, detail="You can only view your own profile")
    student = db.get(Student, student_id)
    if student is None:
        raise HTTPException(status_code=404, detail="Student not found")
    return student_to_dict(student)


@router.get("/complaints", response_model=List[ComplaintOut])
def my_complaints(status: str = "", q: str = "", db: Session = Depends(get_db),
                  user=Depends(require_student)):
    rows = find_complaints(db, student_id=user.student.id, status=status, q=q)
    return [complaint_to_dict(c) for c in rows]


@router.post("/complaints", response_model=ComplaintOut, status_code=201)
def create_complaint(data: ComplaintCreate, request: Request, db: Session = Depends(get_db),
                     user=Depends(require_student)):
    if not complaint_limiter.is_allowed("user:" + str(user.id), settings.complaint_max,
                                        settings.complaint_window_seconds):
        log_security_event(db, "rate_limited", request=request, user=user,
                           detail="too many complaints submitted")
        raise HTTPException(status_code=429, detail="You are submitting complaints too fast. Try again later.")

    complaint = Complaint(student_id=user.student.id, category=data.category,
                          priority=data.priority, description=data.description,
                          status="Pending")
    db.add(complaint)
    db.commit()
    db.refresh(complaint)
    return complaint_to_dict(complaint)


@router.get("/complaints/{complaint_id}", response_model=ComplaintOut)
def get_complaint(complaint_id: int, request: Request, db: Session = Depends(get_db),
                  user=Depends(require_user)):
    complaint = db.get(Complaint, complaint_id)

    if user.role != "admin":
        # a student gets the same 403 whether the complaint exists or not
        is_own = complaint is not None and user.student is not None and complaint.student_id == user.student.id
        if not is_own:
            log_security_event(db, "unauthorized_access", request=request, user=user,
                               detail="tried to read a complaint that is not theirs (id " + str(complaint_id) + ")")
            raise HTTPException(status_code=403, detail="You can only view your own complaints")

    if complaint is None:
        raise HTTPException(status_code=404, detail="Complaint not found")
    return complaint_to_dict(complaint)


@router.get("/notices", response_model=List[NoticeOut])
def list_notices(db: Session = Depends(get_db), user=Depends(require_user)):
    return [notice_to_dict(n) for n in visible_notices(db, user)]


@router.get("/mess", response_model=List[MessOut])
def mess_menu(db: Session = Depends(get_db), user=Depends(require_user)):
    return [mess_to_dict(m) for m in get_mess_menu(db)]
