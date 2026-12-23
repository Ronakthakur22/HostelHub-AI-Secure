# Tests: the SQL reports page and API (admin only, real data, no user input in the SQL)

from app.services.reports import REPORTS


def by_key(admin_client):
    return {r["key"]: r for r in admin_client.get("/api/admin/reports").json()}


def test_reports_are_admin_only(student_client, anon):
    assert student_client.get("/api/admin/reports").status_code == 403
    assert anon.get("/api/admin/reports").status_code == 401
    assert student_client.get("/admin/reports").status_code == 403
    assert anon.get("/admin/reports", follow_redirects=False).status_code == 303


def test_every_report_is_returned(admin_client):
    reports = admin_client.get("/api/admin/reports").json()
    assert [r["key"] for r in reports] == [r["key"] for r in REPORTS]
    for report in reports:
        assert report["sql"].strip().upper().startswith("SELECT")
        assert len(report["columns"]) >= 2


def test_report_numbers_match_the_demo_data(admin_client):
    r = by_key(admin_client)

    occupancy = {row[0]: row[1:] for row in r["room_occupancy"]["rows"]}
    assert occupancy["A-101"] == ["A", 2, 1, 1]
    assert len(occupancy) == 8

    assert r["block_summary"]["rows"] == [["A", 3, 7, 2, 5], ["B", 3, 5, 2, 3], ["C", 2, 5, 1, 4]]
    assert [row[0] for row in r["unresolved_students"]["rows"]] == ["S001", "S002", "S004", "S005"]
    assert r["students_without_room"]["rows"] == [["S006", "Ananya Iyer", "MCA"]]
    assert {row[0] for row in r["complaint_summary"]["rows"]} == {"Cleaning", "Electrical", "Furniture", "Plumbing", "WiFi"}
    assert ["MCA", 0] in r["complaints_per_course"]["rows"]


def test_reports_follow_changes_in_the_data(admin_client):
    body = {"full_name": "Ananya Iyer", "course": "MCA", "year": "1st Year", "contact": "9876543215", "room_code": "A-102"}
    assert admin_client.put("/api/admin/students/6", json=body).status_code == 200
    r = by_key(admin_client)
    assert r["students_without_room"]["rows"] == []
    assert r["block_summary"]["rows"][0] == ["A", 3, 7, 3, 4]

    admin_client.put("/api/admin/complaints/1", json={"status": "Resolved"})
    assert "S001" not in [row[0] for row in by_key(admin_client)["unresolved_students"]["rows"]]


def test_reports_ignore_query_strings(admin_client):
    # the SQL is fixed text. Nothing from the URL can be put into it
    normal = admin_client.get("/api/admin/reports").json()
    attack = admin_client.get("/api/admin/reports", params={"q": "'; DROP TABLE users; --"}).json()
    assert normal == attack
    assert admin_client.get("/api/admin/security/summary").status_code == 200       # tables still exist


def test_reports_page_shows_sql_and_results(admin_client):
    html = admin_client.get("/admin/reports").text
    assert "FROM v_room_occupancy" in html
    assert "GROUP BY block" in html
    assert "HAVING SUM(capacity) &gt; 0" in html           # the SQL text is escaped (&gt; instead of >)
    assert "Ananya Iyer" in html
    assert 'class="nav-link active"' in html                # the sidebar link is highlighted
