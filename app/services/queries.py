# Database queries that are used by BOTH the API routes and the HTML pages.
# Keeping them here means we write each query only once.

from sqlalchemy import or_

from app.models import Complaint, Notice, Student, User, Room, MessMenu
from app.constants import DAYS


def complaint_to_dict(c):
    return {
        "id": c.id,
        "code": c.code,
        "category": c.category,
        "priority": c.priority,
        "status": c.status,
        "description": c.description,
        "admin_response": c.admin_response or "",
        "student_name": c.student.user.full_name,
        "room": c.student.room.code if c.student.room else "",
        "created_at": c.created_at,
        "resolved_at": c.resolved_at,
    }


def find_complaints(db, student_id=None, status="", priority="", category="", q=""):
    # student_id = only that student's complaints (students always pass their own id)
    query = db.query(Complaint).join(Student, Complaint.student_id == Student.id)
    if student_id is not None:
        query = query.filter(Complaint.student_id == student_id)
    if status:
        query = query.filter(Complaint.status == status)
    if priority:
        query = query.filter(Complaint.priority == priority)
    if category:
        query = query.filter(Complaint.category == category)
    if q:
        like = "%" + q.replace("%", "").replace("_", "") + "%"
        query = query.join(User, Student.user_id == User.id).filter(or_(
            Complaint.description.ilike(like),
            Complaint.category.ilike(like),
            User.full_name.ilike(like),
        ))
    return query.order_by(Complaint.created_at.desc(), Complaint.id.desc()).all()


def visible_notices(db, user):
    # students only see notices for "everyone". Admins see all of them.
    query = db.query(Notice)
    if user.role != "admin":
        query = query.filter(Notice.audience == "everyone")
    # pinned first, then newest
    return query.order_by(Notice.pinned.desc(), Notice.created_at.desc(), Notice.id.desc()).all()


def notice_to_dict(n):
    return {
        "id": n.id, "title": n.title, "body": n.body, "pinned": bool(n.pinned),
        "audience": n.audience, "posted_by": n.posted_by, "created_at": n.created_at,
    }


def search_students(db, q=""):
    query = db.query(Student).join(User, Student.user_id == User.id).outerjoin(Room, Student.room_id == Room.id)
    if q:
        like = "%" + q.replace("%", "").replace("_", "") + "%"
        query = query.filter(or_(
            User.full_name.ilike(like),
            Student.course.ilike(like),
            Student.student_code.ilike(like),
            Room.code.ilike(like),
        ))
    return query.order_by(Student.id).all()


def get_mess_menu(db):
    # returns the 7 days in the correct order
    rows = {m.day: m for m in db.query(MessMenu).all()}
    return [rows[d] for d in DAYS if d in rows]


def mess_to_dict(m):
    return {"day": m.day, "breakfast": m.breakfast, "lunch": m.lunch,
            "snacks": m.snacks, "dinner": m.dinner}
