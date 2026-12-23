# ================================================
# pages.py - the HTML pages (what you see in the browser)
# Each route checks the login/role first (using the dependencies),
# gets data from the database, and fills a template.
# ================================================

from fastapi import APIRouter, Depends, Request
from fastapi.responses import RedirectResponse
from sqlalchemy.orm import Session

from app.config import settings
from app.constants import (CATEGORIES, CATEGORY_LABELS, PRIORITIES, STATUSES, YEARS, DAYS)
from app.database import get_db
from app.models import Room, MessMenu
from app.security.dependencies import (get_current_user_or_none, page_user, page_student, page_admin)
from app.services import stats
from app.services.reports import run_reports
from app.services.queries import (find_complaints, visible_notices, get_mess_menu, search_students)
from app.templating import templates
from app.utils import today_name

router = APIRouter(tags=["Pages"], include_in_schema=False)   # pages are not part of the API docs

STUDENT_NAV = [
    {"key": "dashboard", "icon": "📊", "label": "Dashboard", "url": "/student/dashboard"},
    {"key": "complaints", "icon": "🛠️", "label": "My Complaints", "url": "/student/complaints"},
    {"key": "mess", "icon": "🍽️", "label": "Mess Menu", "url": "/student/mess"},
    {"key": "notices", "icon": "📢", "label": "Notices", "url": "/student/notices"},
    {"key": "profile", "icon": "🛏️", "label": "My Room & Profile", "url": "/student/profile"},
    {"key": "assistant", "icon": "🤖", "label": "Ask Assistant", "url": "/assistant"},
]

ADMIN_NAV = [
    {"key": "dashboard", "icon": "📊", "label": "Dashboard", "url": "/admin"},
    {"key": "students", "icon": "👤", "label": "Students", "url": "/admin/students"},
    {"key": "rooms", "icon": "🛏️", "label": "Rooms", "url": "/admin/rooms"},
    {"key": "complaints", "icon": "🛠️", "label": "Complaints", "url": "/admin/complaints"},
    {"key": "notices", "icon": "📢", "label": "Notices", "url": "/admin/notices"},
    {"key": "mess", "icon": "🍽️", "label": "Mess Menu", "url": "/admin/mess"},
    {"key": "reports", "icon": "🗄️", "label": "DB Reports", "url": "/admin/reports"},
    {"key": "security", "icon": "🔐", "label": "Security", "url": "/admin/security"},
    {"key": "assistant", "icon": "🤖", "label": "Ask Assistant", "url": "/assistant"},
]


def render(request, template, user, active, **extra):
    # common values every dashboard page needs (sidebar, user info)
    context = {
        "user": user,
        "active": active,
        "nav_items": ADMIN_NAV if user.role == "admin" else STUDENT_NAV,
    }
    context.update(extra)
    return templates.TemplateResponse(request, template, context)


# ---------------- public pages ----------------

@router.get("/")
def login_page(request: Request, user=Depends(get_current_user_or_none)):
    if user is not None:
        return RedirectResponse("/admin" if user.role == "admin" else "/student/dashboard", status_code=303)
    return templates.TemplateResponse(request, "login.html", {"show_demo_hint": settings.show_demo_hint})


@router.get("/register")
def register_page(request: Request, user=Depends(get_current_user_or_none)):
    if user is not None:
        return RedirectResponse("/", status_code=303)
    return templates.TemplateResponse(request, "register.html", {"years": YEARS})


# ---------------- student pages ----------------

@router.get("/student/dashboard")
def student_dashboard(request: Request, db: Session = Depends(get_db), user=Depends(page_student)):
    student = user.student
    mine = find_complaints(db, student_id=student.id)
    pending = sum(1 for c in mine if c.status == "Pending")
    in_progress = sum(1 for c in mine if c.status == "In Progress")
    resolved = sum(1 for c in mine if c.status == "Resolved")

    notices = visible_notices(db, user)
    today = db.query(MessMenu).filter(MessMenu.day == today_name()).first()

    return render(request, "student/dashboard.html", user, "dashboard",
                  student=student, pending=pending, in_progress=in_progress, resolved=resolved,
                  notice_count=len(notices), latest_notices=notices[:2],
                  today=today, today_day=today_name())


@router.get("/student/complaints")
def student_complaints(request: Request, status: str = "", q: str = "",
                       db: Session = Depends(get_db), user=Depends(page_student)):
    everything = find_complaints(db, student_id=user.student.id)
    shown = find_complaints(db, student_id=user.student.id, status=status, q=q)
    return render(request, "student/complaints.html", user, "complaints",
                  complaints=shown, status=status, q=q,
                  count_pending=sum(1 for c in everything if c.status == "Pending"),
                  count_progress=sum(1 for c in everything if c.status == "In Progress"),
                  count_resolved=sum(1 for c in everything if c.status == "Resolved"),
                  categories=CATEGORIES, category_labels=CATEGORY_LABELS,
                  priorities=PRIORITIES, statuses=STATUSES)


@router.get("/student/mess")
def student_mess(request: Request, day: str = "", db: Session = Depends(get_db),
                 user=Depends(page_student)):
    if day not in DAYS:
        day = today_name()
    menu = get_mess_menu(db)
    selected = next((m for m in menu if m.day == day), None)
    return render(request, "student/mess.html", user, "mess",
                  menu=menu, selected=selected, selected_day=day, today_day=today_name(), days=DAYS)


@router.get("/student/notices")
def student_notices(request: Request, db: Session = Depends(get_db), user=Depends(page_student)):
    return render(request, "student/notices.html", user, "notices",
                  notices=visible_notices(db, user))


@router.get("/student/profile")
def student_profile(request: Request, user=Depends(page_student)):
    return render(request, "student/profile.html", user, "profile",
                  student=user.student, room=user.student.room)


@router.get("/assistant")
def assistant_page(request: Request, user=Depends(page_user)):
    return render(request, "assistant.html", user, "assistant")


# ---------------- admin pages ----------------

@router.get("/admin")
def admin_dashboard(request: Request, db: Session = Depends(get_db), user=Depends(page_admin)):
    numbers = stats.admin_stats(db)
    categories = numbers["complaints_by_category"]
    biggest = max(categories.values()) if categories else 1
    bars = [{"name": name, "count": count, "percent": round(count / biggest * 100)}
            for name, count in categories.items()]
    return render(request, "admin/dashboard.html", user, "dashboard",
                  numbers=numbers, bars=bars, activity=stats.recent_activity(db))


@router.get("/admin/students")
def admin_students(request: Request, q: str = "", db: Session = Depends(get_db),
                   user=Depends(page_admin)):
    return render(request, "admin/students.html", user, "students",
                  students=search_students(db, q), q=q, years=YEARS,
                  rooms=db.query(Room).order_by(Room.code).all())


@router.get("/admin/rooms")
def admin_rooms(request: Request, db: Session = Depends(get_db), user=Depends(page_admin)):
    return render(request, "admin/rooms.html", user, "rooms",
                  rooms=db.query(Room).order_by(Room.code).all())


@router.get("/admin/complaints")
def admin_complaints(request: Request, status: str = "", priority: str = "", category: str = "",
                     q: str = "", db: Session = Depends(get_db), user=Depends(page_admin)):
    return render(request, "admin/complaints.html", user, "complaints",
                  complaints=find_complaints(db, status=status, priority=priority, category=category, q=q),
                  status=status, priority=priority, category=category, q=q,
                  statuses=STATUSES, priorities=PRIORITIES, categories=CATEGORIES)


@router.get("/admin/notices")
def admin_notices(request: Request, db: Session = Depends(get_db), user=Depends(page_admin)):
    return render(request, "admin/notices.html", user, "notices", notices=visible_notices(db, user))


@router.get("/admin/mess")
def admin_mess(request: Request, db: Session = Depends(get_db), user=Depends(page_admin)):
    return render(request, "admin/mess.html", user, "mess", menu=get_mess_menu(db))


@router.get("/admin/security")
def admin_security(request: Request, type: str = "", db: Session = Depends(get_db),
                   user=Depends(page_admin)):
    if type not in stats.EVENT_TYPES:
        type = ""
    return render(request, "admin/security.html", user, "security",
                  summary=stats.security_summary(db), events=stats.recent_events(db, event_type=type),
                  audit=stats.recent_audit(db, 15), selected_type=type,
                  event_types=stats.EVENT_TYPES, event_labels=stats.EVENT_LABELS)


@router.get("/admin/reports")
def admin_reports(request: Request, db: Session = Depends(get_db), user=Depends(page_admin)):
    return render(request, "admin/reports.html", user, "reports", reports=run_reports(db))
