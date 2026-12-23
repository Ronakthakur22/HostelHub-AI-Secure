# ================================================
# dependencies.py - "who is this user?" and "are they allowed?"
#
# Authentication = proving WHO you are (login)
# Authorization  = what you are ALLOWED to do (role check)
# They are two separate steps here:
#   require_user    -> authentication
#   require_admin   -> authorization
# The role always comes from the DATABASE, never from the browser.
# ================================================

from fastapi import Depends, HTTPException, Request
from sqlalchemy.orm import Session

from app.database import get_db
from app.security.sessions import get_user_from_request
from app.services.events import log_security_event


class RedirectException(Exception):
    # raised by page routes to send the browser somewhere else
    def __init__(self, url):
        self.url = url


def get_current_user_or_none(request: Request, db: Session = Depends(get_db)):
    return get_user_from_request(request, db)


# ---------- for JSON API routes ----------

def require_user(user=Depends(get_current_user_or_none)):
    if user is None:
        raise HTTPException(status_code=401, detail="Please log in first")
    return user


def require_admin(request: Request, db: Session = Depends(get_db), user=Depends(require_user)):
    if user.role != "admin":
        log_security_event(db, "unauthorized_access", request=request, user=user,
                           detail="non-admin tried admin API: " + request.method + " " + request.url.path)
        raise HTTPException(status_code=403, detail="Admins only")
    return user


def require_student(request: Request, db: Session = Depends(get_db), user=Depends(require_user)):
    if user.role != "student" or user.student is None:
        log_security_event(db, "unauthorized_access", request=request, user=user,
                           detail="non-student tried student API: " + request.method + " " + request.url.path)
        raise HTTPException(status_code=403, detail="Students only")
    return user


# ---------- for HTML page routes ----------

def page_user(user=Depends(get_current_user_or_none)):
    if user is None:
        raise RedirectException("/")
    return user


def page_student(user=Depends(page_user)):
    if user.role != "student":
        raise RedirectException("/admin")       # admins have their own dashboard
    return user


def page_admin(request: Request, db: Session = Depends(get_db), user=Depends(page_user)):
    if user.role != "admin":
        log_security_event(db, "unauthorized_access", request=request, user=user,
                           detail="non-admin tried admin page: " + request.url.path)
        raise HTTPException(status_code=403, detail="You do not have permission to open this page")
    return user
