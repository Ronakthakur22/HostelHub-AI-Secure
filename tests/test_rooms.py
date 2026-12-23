# Tests: room capacity rules

def student_body(n, room=""):
    return {"full_name": "Test Student", "email": "t" + str(n) + "@demo.com", "password": "Strong-Pass-1",
            "course": "BCA", "year": "1st Year", "room_code": room}


def room_by_code(admin_client, code):
    return [r for r in admin_client.get("/api/admin/rooms").json() if r["code"] == code][0]


def test_room_list_shows_occupancy(admin_client):
    a101 = room_by_code(admin_client, "A-101")
    assert a101["capacity"] == 2
    assert a101["occupied"] == 1
    assert a101["occupants"] == ["Rahul Sharma"]
    assert room_by_code(admin_client, "A-102")["occupied"] == 0


def test_cannot_allocate_more_students_than_capacity(admin_client):
    # A-102 holds 2 students
    assert admin_client.post("/api/admin/students", json=student_body(1, "A-102")).status_code == 201
    assert admin_client.post("/api/admin/students", json=student_body(2, "A-102")).status_code == 201

    response = admin_client.post("/api/admin/students", json=student_body(3, "A-102"))
    assert response.status_code == 400
    assert "full" in response.json()["detail"]

    assert room_by_code(admin_client, "A-102")["occupied"] == 2
    # the failed request must not leave a half-created student behind
    emails = [s["email"] for s in admin_client.get("/api/admin/students").json()]
    assert "t3@demo.com" not in emails


def test_single_room_takes_only_one_student(admin_client):
    base = {"course": "MCA", "year": "1st Year", "contact": ""}
    # Ananya is student 6 and has no room. B-201 has capacity 1
    first = admin_client.put("/api/admin/students/6", json={"full_name": "Ananya Iyer", "room_code": "B-201", **base})
    assert first.status_code == 200
    assert first.json()["room"] == "B-201"

    second = admin_client.put("/api/admin/students/5", json={"full_name": "Karan Singh", "room_code": "B-201", **base})
    assert second.status_code == 400
    # Karan stays in his old room
    karan = [s for s in admin_client.get("/api/admin/students").json() if s["id"] == 5][0]
    assert karan["room"] == "B-202"


def test_student_already_in_room_can_be_saved_again(admin_client):
    body = {"full_name": "Rahul Sharma", "course": "B.Tech CSE", "year": "2nd Year", "contact": "9876543210",
            "room_code": "A-101"}
    assert admin_client.put("/api/admin/students/1", json=body).status_code == 200
    assert room_by_code(admin_client, "A-101")["occupied"] == 1


def test_moving_student_updates_both_rooms(admin_client):
    body = {"full_name": "Rahul Sharma", "course": "B.Tech CSE", "year": "2nd Year", "contact": "9876543210",
            "room_code": "C-302"}
    assert admin_client.put("/api/admin/students/1", json=body).status_code == 200
    assert room_by_code(admin_client, "A-101")["occupied"] == 0
    assert room_by_code(admin_client, "C-302")["occupied"] == 1


def test_unknown_room_is_rejected(admin_client):
    response = admin_client.post("/api/admin/students", json=student_body(9, "Z-999"))
    assert response.status_code == 400


def test_removing_student_frees_the_room(admin_client):
    assert room_by_code(admin_client, "A-101")["occupied"] == 1
    assert admin_client.delete("/api/admin/students/1").status_code == 200
    assert room_by_code(admin_client, "A-101")["occupied"] == 0
    assert admin_client.get("/api/admin/students/1").status_code in (404, 405)


def test_removed_student_cannot_log_in_and_complaints_go(admin_client):
    from tests.conftest import make_client, login, STUDENT_EMAIL, STUDENT_PASSWORD
    admin_client.delete("/api/admin/students/1")
    assert login(make_client(), STUDENT_EMAIL, STUDENT_PASSWORD).status_code == 401
    codes = [c["code"] for c in admin_client.get("/api/admin/complaints").json()]
    assert "CMP001" not in codes


def test_cannot_shrink_room_below_occupancy(admin_client):
    a103 = room_by_code(admin_client, "A-103")
    body = {"code": "A-103", "block": "A", "floor": "1st Floor", "capacity": 1, "facilities": "WiFi"}
    assert admin_client.put("/api/admin/rooms/" + str(a103["id"]), json=body).status_code == 200  # 1 student, cap 1 is fine

    # fill A-102 with two students, then try to shrink it to one
    admin_client.post("/api/admin/students", json=student_body(1, "A-102"))
    admin_client.post("/api/admin/students", json=student_body(2, "A-102"))
    a102 = room_by_code(admin_client, "A-102")
    body = {"code": "A-102", "block": "A", "floor": "1st Floor", "capacity": 1, "facilities": "WiFi"}
    assert admin_client.put("/api/admin/rooms/" + str(a102["id"]), json=body).status_code == 400


def test_add_edit_delete_room(admin_client):
    created = admin_client.post("/api/admin/rooms", json={
        "code": "d-401", "block": "d", "floor": "4th Floor", "capacity": 4, "facilities": "WiFi, AC"})
    assert created.status_code == 201
    data = created.json()
    assert data["code"] == "D-401"                      # stored in capital letters
    assert data["facilities"] == ["WiFi", "AC"]
    assert data["room_type"] == "4-Bed Room"

    duplicate = admin_client.post("/api/admin/rooms", json={
        "code": "D-401", "block": "D", "floor": "4th Floor", "capacity": 2})
    assert duplicate.status_code == 409

    assert admin_client.delete("/api/admin/rooms/" + str(data["id"])).status_code == 200


def test_cannot_delete_room_with_students(admin_client):
    a101 = room_by_code(admin_client, "A-101")
    assert admin_client.delete("/api/admin/rooms/" + str(a101["id"])).status_code == 409


def test_room_validation(admin_client):
    bad = {"code": "E-1", "block": "E", "floor": "1st", "capacity": 0}
    assert admin_client.post("/api/admin/rooms", json=bad).status_code == 422
    bad["capacity"] = 50
    assert admin_client.post("/api/admin/rooms", json=bad).status_code == 422
    bad = {"code": "bad code!", "block": "E", "floor": "1st", "capacity": 2}
    assert admin_client.post("/api/admin/rooms", json=bad).status_code == 422


def test_admin_student_crud_and_search(admin_client):
    created = admin_client.post("/api/admin/students", json=student_body(1))
    assert created.status_code == 201
    new_id = created.json()["id"]
    assert created.json()["student_code"] == "S007"

    assert admin_client.post("/api/admin/students", json=student_body(1)).status_code == 409   # same email

    edited = admin_client.put("/api/admin/students/" + str(new_id), json={
        "full_name": "Changed Name", "course": "MBA", "year": "2nd Year", "contact": "9999988888", "room_code": ""})
    assert edited.status_code == 200
    assert edited.json()["full_name"] == "Changed Name"

    found = admin_client.get("/api/admin/students?q=Changed").json()
    assert len(found) == 1
    assert len(admin_client.get("/api/admin/students?q=A-101").json()) == 1       # search by room
    assert len(admin_client.get("/api/admin/students?q=B.Tech").json()) == 4      # search by course


def test_admin_actions_are_written_to_audit_log(admin_client):
    admin_client.post("/api/admin/students", json=student_body(1))
    admin_client.put("/api/admin/complaints/1", json={"status": "Resolved"})
    audit = admin_client.get("/api/admin/security/audit").json()
    actions = [a["action"] for a in audit]
    assert "added student" in actions
    assert "updated complaint" in actions
    assert audit[0]["actor"] == "Admin"


def test_notices_and_mess_management(admin_client, student_client):
    posted = admin_client.post("/api/admin/notices", json={
        "title": "Water tank cleaning", "body": "Water will be off on Monday morning.", "pinned": True})
    assert posted.status_code == 201
    titles = [n["title"] for n in student_client.get("/api/notices").json()]
    assert titles[0] == "Water tank cleaning"             # pinned + newest comes first

    nid = posted.json()["id"]
    assert admin_client.post("/api/admin/notices/" + str(nid) + "/toggle-pin").json()["pinned"] is False
    assert admin_client.delete("/api/admin/notices/" + str(nid)).status_code == 200
    assert admin_client.delete("/api/admin/notices/" + str(nid)).status_code == 404

    assert admin_client.post("/api/admin/notices", json={"title": "ab", "body": "x"}).status_code == 422

    updated = admin_client.put("/api/admin/mess/Monday", json={
        "breakfast": "Paratha", "lunch": "Dal Rice", "snacks": "Tea", "dinner": "Roti Sabzi"})
    assert updated.status_code == 200
    monday = [m for m in student_client.get("/api/mess").json() if m["day"] == "Monday"][0]
    assert monday["breakfast"] == "Paratha"
    assert admin_client.put("/api/admin/mess/Funday", json={
        "breakfast": "a", "lunch": "a", "snacks": "a", "dinner": "a"}).status_code == 404
