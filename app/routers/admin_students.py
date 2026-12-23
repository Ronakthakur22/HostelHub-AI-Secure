# Admin: manage students (add, edit, remove)

from typing import List

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.database import get_db
from app.models import Student
from app.schemas.auth import StudentCreate, StudentUpdate
from app.schemas.hostel import StudentOut
from app.security.dependencies import require_admin
from app.services.events import log_audit
from app.services.queries import search_students
from app.services.room_service import assign_room
from app.services.student_service import create_student_account, email_exists, student_to_dict

router = APIRouter(prefix="/api/admin/students", tags=["Admin - Students"])


@router.get("", response_model=List[StudentOut])
def list_students(q: str = "", db: Session = Depends(get_db), admin=Depends(require_admin)):
    return [student_to_dict(s) for s in search_students(db, q)]


@router.post("", response_model=StudentOut, status_code=201)
def add_student(data: StudentCreate, db: Session = Depends(get_db), admin=Depends(require_admin)):
    if email_exists(db, data.email):
        raise HTTPException(status_code=409, detail="A user with this email already exists")
    try:
        student = create_student_account(db, data.full_name, data.email, data.password,
                                         data.course, data.year, data.contact, data.room_code)
        log_audit(db, admin, "added student", student.student_code)
        db.commit()
    except ValueError as error:            # room full / room missing
        db.rollback()
        raise HTTPException(status_code=400, detail=str(error))
    except IntegrityError:
        db.rollback()
        raise HTTPException(status_code=409,
                            detail="The database refused this change (duplicate email or a full room)")
    return student_to_dict(student)


@router.put("/{student_id}", response_model=StudentOut)
def edit_student(student_id: int, data: StudentUpdate, db: Session = Depends(get_db),
                 admin=Depends(require_admin)):
    student = db.get(Student, student_id)
    if student is None:
        raise HTTPException(status_code=404, detail="Student not found")

    student.user.full_name = data.full_name
    student.course = data.course
    student.year = data.year
    student.contact = data.contact
    try:
        assign_room(db, student, data.room_code)
    except ValueError as error:
        db.rollback()
        raise HTTPException(status_code=400, detail=str(error))

    log_audit(db, admin, "edited student", student.student_code)
    try:
        db.commit()
    except IntegrityError:               # the database trigger stopped a full room
        db.rollback()
        raise HTTPException(status_code=409, detail="The room changed while saving. Please try again.")
    return student_to_dict(student)


@router.delete("/{student_id}")
def remove_student(student_id: int, db: Session = Depends(get_db), admin=Depends(require_admin)):
    student = db.get(Student, student_id)
    if student is None:
        raise HTTPException(status_code=404, detail="Student not found")

    code = student.student_code
    db.delete(student.user)      # also deletes the student row, complaints and sessions
    log_audit(db, admin, "removed student", code)
    db.commit()                  # the room becomes free automatically
    return {"message": "Student removed"}
