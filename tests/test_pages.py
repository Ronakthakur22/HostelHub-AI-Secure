# Tests: HTML pages open correctly and user text is escaped (XSS protection)

import re

import pytest

STUDENT_PAGES = ["/student/dashboard", "/student/complaints", "/student/mess", "/student/notices",
                 "/student/profile", "/assistant"]
ADMIN_PAGES = ["/admin", "/admin/students", "/admin/rooms", "/admin/complaints", "/admin/notices", "/admin/reports",
               "/admin/mess", "/admin/security", "/assistant"]

XSS_TEXT = '<script>alert("xss")</script><img src=x onerror=alert(2)>'


@pytest.mark.parametrize("path", STUDENT_PAGES)
def test_student_pages_open(student_client, path):
    assert student_client.get(path).status_code == 200


@pytest.mark.parametrize("path", ADMIN_PAGES)
def test_admin_pages_open(admin_client, path):
    assert admin_client.get(path).status_code == 200


def test_public_pages_open(anon):
    assert anon.get("/").status_code == 200
    assert anon.get("/register").status_code == 200


def test_static_files_are_served(anon):
    assert anon.get("/static/css/style.css").status_code == 200
    assert anon.get("/static/js/common.js").status_code == 200


def test_complaint_text_is_escaped_for_student_and_admin(student_client, admin_client):
    created = student_client.post("/api/complaints", json={
        "category": "Other", "priority": "Low", "description": "My problem " + XSS_TEXT})
    assert created.status_code == 201

    for client, path in [(student_client, "/student/complaints"), (admin_client, "/admin/complaints")]:
        html = client.get(path).text
        assert "<script>alert" not in html
        assert "<img src=x" not in html
        assert "&lt;script&gt;" in html


def test_admin_reply_is_escaped_for_student(admin_client, student_client):
    admin_client.put("/api/admin/complaints/1", json={"admin_response": "Fixed " + XSS_TEXT})
    html = student_client.get("/student/complaints").text
    assert "<script>alert" not in html and "&lt;script&gt;" in html


def test_notice_text_is_escaped_everywhere(admin_client, student_client):
    admin_client.post("/api/admin/notices", json={"title": 'Notice "><script>alert(3)</script>', "body": XSS_TEXT})
    for client, path in [(student_client, "/student/notices"), (admin_client, "/admin/notices"),
                         (student_client, "/student/dashboard")]:
        html = client.get(path).text
        assert "<script>alert" not in html, path
        assert "<img src=x" not in html, path


def test_mess_text_is_escaped(admin_client, student_client):
    admin_client.put("/api/admin/mess/Monday", json={
        "breakfast": XSS_TEXT, "lunch": "a", "snacks": "a", "dinner": "a"})
    html = student_client.get("/student/mess?day=Monday").text
    assert "<script>alert" not in html
    assert "<img src=x" not in html
    assert "<script>alert" not in admin_client.get("/admin/mess").text


def test_search_text_is_escaped_in_the_search_box(admin_client):
    html = admin_client.get("/admin/students", params={"q": '"><script>alert(1)</script>'}).text
    assert "<script>alert" not in html


def test_pages_have_no_inline_scripts_or_handlers(student_client, admin_client, anon):
    # the Content Security Policy blocks inline code, so our pages must not contain any
    pages = [(student_client, p) for p in STUDENT_PAGES] + [(admin_client, p) for p in ADMIN_PAGES] + \
            [(anon, "/"), (anon, "/register")]
    for client, path in pages:
        html = client.get(path).text
        assert not re.search(r"<script(?![^>]*\bsrc=)", html), path
        assert not re.search(r"\son(click|load|error|submit|change)\s*=", html), path


def test_private_pages_are_not_cached(student_client):
    assert student_client.get("/student/dashboard").headers["cache-control"] == "no-store"


def test_mess_page_handles_bad_day(student_client):
    assert student_client.get("/student/mess?day=<script>").status_code == 200
    assert student_client.get("/student/mess?day=Funday").status_code == 200


def test_login_page_shows_demo_hint_only_in_development(anon, monkeypatch):
    from app.config import settings
    assert "Demo Login" in anon.get("/").text
    monkeypatch.setattr(settings, "show_demo_hint", False)
    assert "Demo Login" not in anon.get("/").text
