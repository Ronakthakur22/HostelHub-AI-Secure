# Tests: login, logout, register, sessions, password hashing

from app.models import User, LoginSession
from tests.conftest import (make_client, login, ADMIN_EMAIL, ADMIN_PASSWORD,
                            STUDENT_EMAIL, STUDENT_PASSWORD)
from tests.helpers import count_events, get_events


def test_student_login_success(anon):
    response = login(anon, STUDENT_EMAIL, STUDENT_PASSWORD)
    assert response.status_code == 200
    assert response.json()["redirect"] == "/student/dashboard"
    assert response.json()["user"]["role"] == "student"
    # the session cookie must not be readable by JavaScript
    assert "httponly" in response.headers["set-cookie"].lower()


def test_admin_login_success(anon):
    response = login(anon, ADMIN_EMAIL, ADMIN_PASSWORD)
    assert response.status_code == 200
    assert response.json()["redirect"] == "/admin"
    assert response.json()["user"]["role"] == "admin"


def test_invalid_login_wrong_password(anon):
    response = login(anon, STUDENT_EMAIL, "wrong-password-1")
    assert response.status_code == 401
    assert response.json()["detail"] == "Wrong email or password"


def test_invalid_login_unknown_email_gives_same_message(anon):
    # we must not tell the attacker which emails exist
    response = login(anon, "nobody@demo.com", "whatever123")
    assert response.status_code == 401
    assert response.json()["detail"] == "Wrong email or password"


def test_failed_login_is_logged_without_secrets(anon):
    login(anon, STUDENT_EMAIL, "my-secret-guess-77")
    events = get_events("failed_login")
    assert len(events) == 1
    detail = events[0]["detail"]
    assert "my-secret-guess-77" not in detail          # never log passwords
    assert STUDENT_EMAIL not in detail                 # email is masked
    assert "s***@demo.com" in detail


def test_password_is_stored_as_a_hash(db):
    user = db.query(User).filter(User.email == STUDENT_EMAIL).first()
    assert user.password_hash != STUDENT_PASSWORD
    assert user.password_hash.startswith("$2")         # bcrypt hashes start with $2


def test_login_requires_both_fields(anon):
    response = anon.post("/api/auth/login", json={"email": STUDENT_EMAIL})
    assert response.status_code == 422


def test_logout_ends_the_session(student_client):
    assert student_client.get("/api/auth/me").status_code == 200
    old_cookie = student_client.cookies.get("hostelhub_session")

    assert student_client.post("/api/auth/logout").status_code == 200
    assert student_client.get("/api/auth/me").status_code == 401

    # even if someone kept the old cookie, the server deleted the session
    other = make_client()
    other.cookies.set("hostelhub_session", old_cookie)
    assert other.get("/api/auth/me").status_code == 401


def test_only_token_hash_is_stored(student_client, db):
    token = student_client.cookies.get("hostelhub_session")
    rows = db.query(LoginSession).all()
    assert len(rows) == 1
    assert rows[0].token_hash != token


def test_fake_cookie_is_rejected(anon):
    anon.cookies.set("hostelhub_session", "admin")
    assert anon.get("/api/auth/me").status_code == 401


def test_register_creates_student_and_logs_in(anon, db):
    response = anon.post("/api/auth/register", json={
        "full_name": "Meera Nair", "email": "Meera@Demo.com", "password": "Strong-Pass-1",
        "course": "B.Tech ECE", "year": "1st Year", "contact": "9123456780"})
    assert response.status_code == 201
    assert response.json()["redirect"] == "/student/dashboard"

    me = anon.get("/api/auth/me").json()
    assert me["email"] == "meera@demo.com"             # email is stored in lowercase
    assert me["role"] == "student"                     # self-registration can never make an admin

    profile = anon.get("/api/student/me").json()
    assert profile["student_code"] == "S007"
    assert profile["room"] is None


def test_register_cannot_choose_role(anon):
    response = anon.post("/api/auth/register", json={
        "full_name": "Evil User", "email": "evil@demo.com", "password": "Strong-Pass-1",
        "course": "BCA", "year": "1st Year", "role": "admin"})
    assert response.status_code == 201
    assert anon.get("/api/auth/me").json()["role"] == "student"
    assert anon.get("/api/admin/stats").status_code == 403


def test_register_weak_password(anon):
    response = anon.post("/api/auth/register", json={
        "full_name": "Meera Nair", "email": "meera@demo.com", "password": "abc",
        "course": "BCA", "year": "1st Year"})
    assert response.status_code == 422


def test_register_password_without_number(anon):
    response = anon.post("/api/auth/register", json={
        "full_name": "Meera Nair", "email": "meera@demo.com", "password": "onlyletters",
        "course": "BCA", "year": "1st Year"})
    assert response.status_code == 422


def test_register_duplicate_email(anon):
    response = anon.post("/api/auth/register", json={
        "full_name": "Another Rahul", "email": STUDENT_EMAIL, "password": "Strong-Pass-1",
        "course": "BCA", "year": "1st Year"})
    assert response.status_code == 409


def test_register_invalid_inputs(anon):
    bad = [
        {"full_name": "<script>alert(1)</script>", "email": "a@demo.com"},
        {"full_name": "Good Name", "email": "not-an-email"},
        {"full_name": "Good Name", "email": "a@demo.com", "contact": "12345"},
        {"full_name": "Good Name", "email": "a@demo.com", "year": "9th Year"},
    ]
    for extra in bad:
        body = {"full_name": "Good Name", "email": "a@demo.com", "password": "Strong-Pass-1",
                "course": "BCA", "year": "1st Year"}
        body.update(extra)
        assert anon.post("/api/auth/register", json=body).status_code == 422, extra


def test_protected_api_needs_login(anon):
    assert anon.get("/api/complaints").status_code == 401
    assert anon.get("/api/notices").status_code == 401


def test_csrf_header_is_required():
    # a request without our custom header is rejected (cross-site forms cannot add it)
    from fastapi.testclient import TestClient
    from app.main import app
    plain_client = TestClient(app)
    response = plain_client.post("/api/auth/login",
                                 json={"email": STUDENT_EMAIL, "password": STUDENT_PASSWORD})
    assert response.status_code == 403


def test_change_password(student_client):
    wrong = student_client.post("/api/auth/change-password",
                                json={"current_password": "nope-nope-1", "new_password": "Brand-New-Pass-9"})
    assert wrong.status_code == 400

    ok = student_client.post("/api/auth/change-password",
                             json={"current_password": STUDENT_PASSWORD, "new_password": "Brand-New-Pass-9"})
    assert ok.status_code == 200

    fresh = make_client()
    assert login(fresh, STUDENT_EMAIL, STUDENT_PASSWORD).status_code == 401
    assert login(fresh, STUDENT_EMAIL, "Brand-New-Pass-9").status_code == 200


def test_security_headers_present(anon):
    response = anon.get("/")
    assert response.headers["x-content-type-options"] == "nosniff"
    assert response.headers["x-frame-options"] == "DENY"
    assert "script-src 'self'" in response.headers["content-security-policy"]
