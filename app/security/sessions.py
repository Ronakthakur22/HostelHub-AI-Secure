# ================================================
# sessions.py - login sessions
# After login we give the browser a random token in a cookie.
# In the database we only save the HASH of the token,
# so if the database leaks, nobody can use the sessions.
# ================================================

import hashlib
import secrets
from datetime import timedelta

from app.config import settings
from app.models import User, LoginSession
from app.utils import now_utc

COOKIE_NAME = "hostelhub_session"


def hash_token(token):
    return hashlib.sha256(token.encode("utf-8")).hexdigest()


def create_session(db, user):
    token = secrets.token_urlsafe(32)      # 32 random bytes, impossible to guess
    row = LoginSession(
        token_hash=hash_token(token),
        user_id=user.id,
        expires_at=now_utc() + timedelta(hours=settings.session_hours),
    )
    db.add(row)
    db.commit()
    return token


def get_user_from_request(request, db):
    # returns the logged in User, or None
    token = request.cookies.get(COOKIE_NAME)
    if not token:
        return None

    row = db.query(LoginSession).filter(LoginSession.token_hash == hash_token(token)).first()
    if row is None:
        return None

    # expired session -> delete it
    if row.expires_at < now_utc():
        db.delete(row)
        db.commit()
        return None

    user = db.get(User, row.user_id)
    if user is None or not user.is_active:
        return None
    return user


def delete_session(db, token):
    if not token:
        return
    row = db.query(LoginSession).filter(LoginSession.token_hash == hash_token(token)).first()
    if row is not None:
        db.delete(row)
        db.commit()


def set_session_cookie(response, token):
    response.set_cookie(
        key=COOKIE_NAME,
        value=token,
        httponly=True,                      # JavaScript cannot read this cookie (stops XSS theft)
        samesite="lax",                     # not sent on cross-site POST requests (helps against CSRF)
        secure=settings.cookie_secure,      # only over https when true
        max_age=settings.session_hours * 3600,
    )
