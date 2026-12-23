# Login, register, logout (all JSON API)

from fastapi import APIRouter, Depends, HTTPException, Request, Response
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.config import settings
from app.database import get_db
from app.models import User, LoginSession
from app.schemas.auth import LoginRequest, RegisterRequest, ChangePasswordRequest, UserOut
from app.security.dependencies import require_user
from app.security.passwords import hash_password, verify_password, DUMMY_HASH
from app.security.rate_limit import login_limiter, register_limiter
from app.security.sessions import (create_session, delete_session, set_session_cookie,
                                   hash_token, COOKIE_NAME)
from app.services.events import log_security_event, get_client_ip
from app.services.student_service import create_student_account, email_exists
from app.utils import mask_email

router = APIRouter(prefix="/api/auth", tags=["Authentication"])


def home_for(user):
    return "/admin" if user.role == "admin" else "/student/dashboard"


@router.post("/login")
def login(data: LoginRequest, request: Request, response: Response, db: Session = Depends(get_db)):
    ip = get_client_ip(request)

    # rate limiting: too many attempts from one IP, or for one email from one IP
    ip_ok = login_limiter.is_allowed("ip:" + ip, settings.login_ip_max, settings.login_window_seconds)
    acct_ok = login_limiter.is_allowed("acct:" + ip + ":" + data.email,
                                       settings.login_max_attempts, settings.login_window_seconds)
    if not (ip_ok and acct_ok):
        log_security_event(db, "rate_limited", request=request,
                           detail="too many login attempts for " + mask_email(data.email))
        raise HTTPException(status_code=429, detail="Too many login attempts. Please wait a minute and try again.")

    user = db.query(User).filter(User.email == data.email).first()

    if user is None:
        verify_password(data.password, DUMMY_HASH)      # same time as a real check
        password_ok = False
    else:
        password_ok = verify_password(data.password, user.password_hash)

    if not password_ok or not user.is_active:
        log_security_event(db, "failed_login", request=request, user=user,
                           detail="failed login for " + mask_email(data.email))
        # same message for "no such email" and "wrong password"
        raise HTTPException(status_code=401, detail="Wrong email or password")

    token = create_session(db, user)
    set_session_cookie(response, token)
    return {"message": "Login successful", "redirect": home_for(user),
            "user": {"id": user.id, "full_name": user.full_name, "role": user.role}}


@router.post("/register", status_code=201)
def register(data: RegisterRequest, request: Request, response: Response, db: Session = Depends(get_db)):
    ip = get_client_ip(request)
    if not register_limiter.is_allowed("reg:" + ip, settings.register_max, settings.register_window_seconds):
        log_security_event(db, "rate_limited", request=request, detail="too many registrations from one ip")
        raise HTTPException(status_code=429, detail="Too many registrations. Please try again later.")

    if email_exists(db, data.email):
        raise HTTPException(status_code=409, detail="This email is already registered")

    try:
        student = create_student_account(db, data.full_name, data.email, data.password,
                                         data.course, data.year, data.contact)
        db.commit()
    except IntegrityError:
        db.rollback()
        raise HTTPException(status_code=409, detail="This email is already registered")

    token = create_session(db, student.user)
    set_session_cookie(response, token)
    return {"message": "Account created", "redirect": "/student/dashboard"}


@router.post("/logout")
def logout(request: Request, response: Response, db: Session = Depends(get_db)):
    delete_session(db, request.cookies.get(COOKIE_NAME))      # removes it from the database too
    response.delete_cookie(COOKIE_NAME)
    return {"message": "Logged out"}


@router.get("/me", response_model=UserOut)
def me(user=Depends(require_user)):
    return {"id": user.id, "full_name": user.full_name, "email": user.email, "role": user.role}


@router.post("/change-password")
def change_password(data: ChangePasswordRequest, request: Request,
                    db: Session = Depends(get_db), user=Depends(require_user)):
    if not verify_password(data.current_password, user.password_hash):
        log_security_event(db, "failed_login", request=request, user=user,
                           detail="wrong current password on change-password")
        raise HTTPException(status_code=400, detail="Current password is wrong")

    user.password_hash = hash_password(data.new_password)
    # log out every other browser of this user
    current = hash_token(request.cookies.get(COOKIE_NAME, ""))
    db.query(LoginSession).filter(LoginSession.user_id == user.id,
                                  LoginSession.token_hash != current).delete()
    db.commit()
    return {"message": "Password changed"}
