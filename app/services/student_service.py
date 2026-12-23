# Creating students. Used by the register page AND by the admin "Add Student" button.

import secrets

from app.models import User, Student
from app.security.passwords import hash_password
from app.services.room_service import assign_room
from app.utils import now_utc


def email_exists(db, email):
    return db.query(User).filter(User.email == email).first() is not None


def create_student_account(db, full_name, email, password, course, year,
                           contact="", room_code="", join_date=None):
    # NOTE: does not commit. The caller commits (or rolls back on error).
    user = User(full_name=full_name, email=email,
                password_hash=hash_password(password), role="student")
    db.add(user)
    db.flush()                                   # flush gives the user an id

    student = Student(
        user_id=user.id,
        student_code="T" + secrets.token_hex(4),     # temporary, replaced below
        course=course,
        year=year,
        contact=contact,
        join_date=join_date or now_utc(),
    )
    db.add(student)
    db.flush()
    student.student_code = "S" + str(student.id).zfill(3)   # id 7 -> S007

    assign_room(db, student, room_code)          # may raise ValueError (room full)
    return student


def student_to_dict(student):
    return {
        "id": student.id,
        "student_code": student.student_code,
        "full_name": student.user.full_name,
        "email": student.user.email,
        "course": student.course,
        "year": student.year,
        "contact": student.contact or "",
        "room": student.room.code if student.room else None,
        "join_date": student.join_date,
    }
