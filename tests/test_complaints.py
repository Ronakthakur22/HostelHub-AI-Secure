# Tests: complaint creation, status updates, search and filters

from tests.helpers import count_events


def new_complaint(client, **extra):
    body = {"category": "WiFi", "priority": "High", "description": "The WiFi in my room is not working at all."}
    body.update(extra)
    return client.post("/api/complaints", json=body)


def test_student_creates_complaint(student_client):
    response = new_complaint(student_client)
    assert response.status_code == 201
    data = response.json()
    assert data["status"] == "Pending"
    assert data["code"] == "CMP006"
    assert data["student_name"] == "Rahul Sharma"
    assert data["room"] == "A-101"
    assert len(student_client.get("/api/complaints").json()) == 2


def test_complaint_validation(student_client):
    assert new_complaint(student_client, category="Hacking").status_code == 422
    assert new_complaint(student_client, priority="Urgent!!!").status_code == 422
    assert new_complaint(student_client, description="short").status_code == 422
    assert new_complaint(student_client, description="x" * 1001).status_code == 422
    assert student_client.post("/api/complaints", json={"category": "WiFi"}).status_code == 422


def test_student_cannot_set_status_or_owner_when_creating(student_client):
    response = new_complaint(student_client, status="Resolved", student_id=2)
    assert response.status_code == 201
    assert response.json()["status"] == "Pending"
    assert response.json()["student_name"] == "Rahul Sharma"


def test_admin_updates_status_and_adds_response(admin_client, student_client):
    response = admin_client.put("/api/admin/complaints/1",
                                json={"status": "In Progress", "admin_response": "Electrician will come tomorrow."})
    assert response.status_code == 200
    assert response.json()["status"] == "In Progress"

    # the student can see the reply
    mine = student_client.get("/api/complaints/1").json()
    assert mine["status"] == "In Progress"
    assert mine["admin_response"] == "Electrician will come tomorrow."


def test_resolving_sets_and_clears_resolved_date(admin_client):
    resolved = admin_client.put("/api/admin/complaints/1", json={"status": "Resolved"}).json()
    assert resolved["resolved_at"] is not None
    reopened = admin_client.put("/api/admin/complaints/1", json={"status": "Pending"}).json()
    assert reopened["resolved_at"] is None


def test_invalid_status_and_empty_update(admin_client):
    assert admin_client.put("/api/admin/complaints/1", json={"status": "Done-ish"}).status_code == 422
    assert admin_client.put("/api/admin/complaints/1", json={}).status_code == 400
    assert admin_client.put("/api/admin/complaints/999", json={"status": "Resolved"}).status_code == 404


def test_student_cannot_update_status(student_client):
    response = student_client.put("/api/admin/complaints/1", json={"status": "Resolved"})
    assert response.status_code == 403


def test_admin_filters(admin_client):
    everything = admin_client.get("/api/admin/complaints").json()
    assert len(everything) == 5

    pending = admin_client.get("/api/admin/complaints?status=Pending").json()
    assert {c["status"] for c in pending} == {"Pending"}
    assert len(pending) == 2

    high = admin_client.get("/api/admin/complaints?priority=High").json()
    assert len(high) == 2

    plumbing = admin_client.get("/api/admin/complaints?category=Plumbing").json()
    assert len(plumbing) == 1

    both = admin_client.get("/api/admin/complaints?status=Pending&priority=High").json()
    assert len(both) == 1


def test_admin_search(admin_client):
    by_text = admin_client.get("/api/admin/complaints?q=fan").json()
    assert len(by_text) == 1 and by_text[0]["category"] == "Electrical"

    by_student = admin_client.get("/api/admin/complaints?q=priya").json()
    assert len(by_student) == 1 and by_student[0]["student_name"] == "Priya Patel"

    assert admin_client.get("/api/admin/complaints?q=zzzznothing").json() == []


def test_search_treats_special_characters_as_plain_text(admin_client):
    # SQL injection attempt: the ORM sends it as a parameter, so it is just text
    response = admin_client.get("/api/admin/complaints", params={"q": "' OR 1=1 --"})
    assert response.status_code == 200
    assert response.json() == []
    response = admin_client.get("/api/admin/complaints", params={"q": "%"})
    assert response.status_code == 200


def test_student_filter_and_search(student_client):
    assert len(student_client.get("/api/complaints?status=Resolved").json()) == 0
    assert len(student_client.get("/api/complaints?status=Pending").json()) == 1
    assert len(student_client.get("/api/complaints?q=fan").json()) == 1


def test_complaint_rate_limit(student_client):
    from app.config import settings
    settings.complaint_max = 3
    codes = [new_complaint(student_client).status_code for _ in range(5)]
    assert codes == [201, 201, 201, 429, 429]
    assert count_events("rate_limited") == 2
