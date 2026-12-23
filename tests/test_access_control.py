# Tests: authentication vs authorization (who may do what)

import pytest

from tests.helpers import count_events, get_events

ADMIN_ENDPOINTS = [
    ("GET", "/api/admin/stats", None),
    ("GET", "/api/admin/students", None),
    ("POST", "/api/admin/students", {"full_name": "Hack Er", "email": "h@demo.com", "password": "Strong-Pass-1",
                                     "course": "BCA", "year": "1st Year"}),
    ("PUT", "/api/admin/students/2", {"full_name": "Hack Er", "course": "BCA", "year": "1st Year"}),
    ("DELETE", "/api/admin/students/2", None),
    ("GET", "/api/admin/rooms", None),
    ("POST", "/api/admin/rooms", {"code": "Z-999", "block": "Z", "floor": "1st", "capacity": 2}),
    ("DELETE", "/api/admin/rooms/2", None),
    ("GET", "/api/admin/complaints", None),
    ("PUT", "/api/admin/complaints/1", {"status": "Resolved"}),
    ("GET", "/api/admin/notices", None),
    ("POST", "/api/admin/notices", {"title": "Fake notice", "body": "Fake notice body"}),
    ("DELETE", "/api/admin/notices/1", None),
    ("GET", "/api/admin/mess", None),
    ("PUT", "/api/admin/mess/Monday", {"breakfast": "x", "lunch": "x", "snacks": "x", "dinner": "x"}),
    ("GET", "/api/admin/security/summary", None),
    ("GET", "/api/admin/security/events", None),
    ("GET", "/api/admin/security/audit", None),
]


@pytest.mark.parametrize("method,url,body", ADMIN_ENDPOINTS)
def test_student_cannot_use_admin_endpoints(student_client, method, url, body):
    response = student_client.request(method, url, json=body)
    assert response.status_code == 403


@pytest.mark.parametrize("method,url,body", ADMIN_ENDPOINTS)
def test_anonymous_cannot_use_admin_endpoints(anon, method, url, body):
    response = anon.request(method, url, json=body)
    assert response.status_code == 401


def test_blocked_admin_access_is_logged(student_client):
    assert count_events("unauthorized_access") == 0
    student_client.get("/api/admin/students")
    events = get_events("unauthorized_access")
    assert len(events) == 1
    assert "admin API" in events[0]["detail"]


def test_student_cannot_change_data_through_admin_endpoints(student_client, admin_client):
    student_client.delete("/api/admin/students/2")
    student_client.put("/api/admin/complaints/1", json={"status": "Resolved"})
    # nothing changed
    assert len(admin_client.get("/api/admin/students").json()) == 6
    complaint = [c for c in admin_client.get("/api/admin/complaints").json() if c["id"] == 1][0]
    assert complaint["status"] == "Pending"


def test_student_cannot_read_another_students_profile(student_client):
    # Rahul is student 1, Priya is student 2
    assert student_client.get("/api/students/1").status_code == 200
    assert student_client.get("/api/students/2").status_code == 403
    assert count_events("unauthorized_access") == 1


def test_student_gets_same_error_for_missing_profile(student_client):
    # no hint about which ids exist
    assert student_client.get("/api/students/999").status_code == 403


def test_admin_can_read_any_profile(admin_client):
    assert admin_client.get("/api/students/2").status_code == 200
    assert admin_client.get("/api/students/999").status_code == 404


def test_student_cannot_read_another_students_complaint(student_client):
    # complaint 1 belongs to Rahul, complaint 2 to Priya
    assert student_client.get("/api/complaints/1").status_code == 200
    assert student_client.get("/api/complaints/2").status_code == 403
    assert student_client.get("/api/complaints/999").status_code == 403
    assert count_events("unauthorized_access") == 2


def test_complaint_list_only_contains_own_complaints(student_client, student2_client):
    mine = student_client.get("/api/complaints").json()
    assert len(mine) == 1
    assert mine[0]["student_name"] == "Rahul Sharma"

    priya = student2_client.get("/api/complaints").json()
    assert len(priya) == 1
    assert priya[0]["student_name"] == "Priya Patel"


def test_student_cannot_spy_with_query_parameters(student_client):
    # trying to pass someone else's id in the URL does nothing
    response = student_client.get("/api/complaints?student_id=2&q=")
    names = {c["student_name"] for c in response.json()}
    assert names == {"Rahul Sharma"}


def test_student_does_not_see_staff_only_notices(student_client, admin_client):
    student_titles = [n["title"] for n in student_client.get("/api/notices").json()]
    admin_titles = [n["title"] for n in admin_client.get("/api/notices").json()]
    assert "Staff Meeting: Night Inspection Roster" not in student_titles
    assert "Staff Meeting: Night Inspection Roster" in admin_titles
    assert len(admin_titles) == len(student_titles) + 1


def test_admin_account_cannot_use_student_only_api(admin_client):
    assert admin_client.get("/api/complaints").status_code == 403
    assert admin_client.post("/api/complaints", json={
        "category": "WiFi", "priority": "Low", "description": "this should not work"}).status_code == 403


def test_page_access_rules(student_client, admin_client, anon):
    # student opening an admin page -> 403 error page
    assert student_client.get("/admin").status_code == 403
    assert student_client.get("/admin/security").status_code == 403

    # not logged in -> sent back to the login page
    response = anon.get("/student/dashboard", follow_redirects=False)
    assert response.status_code == 303
    assert response.headers["location"] == "/"
    response = anon.get("/admin", follow_redirects=False)
    assert response.headers["location"] == "/"

    # admin opening a student page -> sent to the admin dashboard
    response = admin_client.get("/student/dashboard", follow_redirects=False)
    assert response.status_code == 303
    assert response.headers["location"] == "/admin"

    assert admin_client.get("/admin").status_code == 200


def test_logged_in_user_is_redirected_away_from_login(student_client):
    response = student_client.get("/", follow_redirects=False)
    assert response.status_code == 303
    assert response.headers["location"] == "/student/dashboard"


def test_unknown_page_shows_404(anon):
    assert anon.get("/no-such-page").status_code == 404


def test_deactivated_user_cannot_use_old_session(student_client, db):
    from app.models import User
    user = db.query(User).filter(User.email == "student@demo.com").first()
    user.is_active = False
    db.commit()
    assert student_client.get("/api/auth/me").status_code == 401
