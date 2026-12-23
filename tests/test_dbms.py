# Tests: DBMS fundamentals (constraints, keys, triggers, views, indexes, ACID, backup).
# Most of these talk to the database with RAW SQL on purpose. This proves that the
# DATABASE refuses wrong data, even when the Python code is not involved.

import os
import re
import sqlite3

import pytest
from sqlalchemy import inspect, text
from sqlalchemy.exc import IntegrityError, OperationalError

from app.database import engine, SessionLocal
from app.db_extras import install_db_objects, VIEWS, TRIGGERS
from scripts.backup_db import copy_database, make_backup, restore_backup, sqlite_path_from_url
from tests.conftest import TEST_DB


def run(sql, **params):
    with engine.begin() as conn:
        return conn.execute(text(sql), params)


def rows(sql, **params):
    with engine.connect() as conn:
        return [list(r) for r in conn.execute(text(sql), params).fetchall()]


def one(sql, **params):
    return rows(sql, **params)[0][0]


def add_user_and_student(email, room_code):
    # creates a user + student with raw SQL (no Python rules are used)
    run("INSERT INTO users (full_name, email, password_hash, role, is_active, created_at) "
        "VALUES ('Raw Person', :e, 'x', 'student', 1, '2025-01-01 00:00:00')", e=email)
    user_id = one("SELECT id FROM users WHERE email = :e", e=email)
    run("INSERT INTO students (user_id, student_code, course, year, contact, room_id) "
        "VALUES (:u, :c, 'BCA', '1st Year', '', (SELECT id FROM rooms WHERE code = :r))",
        u=user_id, c="R" + str(user_id), r=room_code)


# ---------------- CHECK constraints (domain integrity) ----------------

CHECK_CASES = [
    ("UPDATE rooms SET capacity = 0 WHERE code = 'A-102'", "ck_rooms_capacity"),
    ("UPDATE rooms SET capacity = 7 WHERE code = 'A-102'", "ck_rooms_capacity"),
    ("UPDATE users SET role = 'superuser' WHERE id = 2", "ck_users_role"),
    ("UPDATE complaints SET priority = 'Urgent' WHERE id = 1", "ck_complaints_priority"),
    ("UPDATE complaints SET status = 'Done' WHERE id = 1", "ck_complaints_status"),
    ("UPDATE complaints SET resolved_at = '2025-01-01 10:00:00' WHERE id = 1", "ck_complaints_resolved_date"),
    ("UPDATE students SET contact = '12345' WHERE id = 1", "ck_students_contact"),
    ("UPDATE students SET year = '9th Year' WHERE id = 1", "ck_students_year"),
    ("UPDATE notices SET audience = 'friends' WHERE id = 1", "ck_notices_audience"),
    ("UPDATE mess_menu SET day = 'Funday' WHERE id = 1", "ck_mess_menu_day"),
    ("UPDATE knowledge_docs SET access_level = 'secret' WHERE id = 1", "ck_knowledge_access_level"),
    ("INSERT INTO security_events (event_type, severity) VALUES ('x', 'loud')", "ck_events_severity"),
    ("INSERT INTO security_events (event_type, severity, risk_score) VALUES ('x', 'info', 150)", "ck_events_risk_score"),
]


@pytest.mark.parametrize("sql,constraint", CHECK_CASES)
def test_check_constraints_refuse_bad_data(sql, constraint):
    with pytest.raises(IntegrityError) as error:
        run(sql)
    assert constraint in str(error.value)


def test_check_constraints_accept_good_data():
    run("UPDATE rooms SET capacity = 6 WHERE code = 'A-102'")
    run("UPDATE complaints SET status = 'Resolved', resolved_at = '2025-02-01 10:00:00' WHERE id = 1")
    run("UPDATE students SET contact = '' WHERE id = 1")
    run("INSERT INTO security_events (event_type, severity, risk_score) VALUES ('x', 'info', 100)")
    assert one("SELECT capacity FROM rooms WHERE code = 'A-102'") == 6


# ---------------- keys: PRIMARY, UNIQUE, NOT NULL, FOREIGN ----------------

def test_unique_constraints():
    with pytest.raises(IntegrityError):
        run("INSERT INTO users (full_name, email, password_hash, role) VALUES ('Copy', 'student@demo.com', 'x', 'student')")
    with pytest.raises(IntegrityError):
        run("INSERT INTO rooms (code, block, floor, capacity) VALUES ('A-101', 'A', '1st', 2)")
    with pytest.raises(IntegrityError):
        run("UPDATE students SET student_code = 'S002' WHERE id = 1")
    with pytest.raises(IntegrityError):
        run("INSERT INTO facilities (name) VALUES ('WiFi')")


def test_not_null_constraints():
    with pytest.raises(IntegrityError):
        run("INSERT INTO rooms (block, floor, capacity) VALUES ('X', '1st', 2)")
    with pytest.raises(IntegrityError):
        run("INSERT INTO users (full_name, password_hash, role) VALUES ('No Email', 'x', 'student')")


def test_foreign_keys_are_enforced():
    with pytest.raises(IntegrityError):
        run("INSERT INTO complaints (student_id, category, priority, status, description) "
            "VALUES (9999, 'WiFi', 'Low', 'Pending', 'x')")
    with pytest.raises(IntegrityError):
        run("INSERT INTO students (user_id, student_code, course, year, contact) VALUES (9999, 'S900', 'BCA', '1st Year', '')")
    with pytest.raises(IntegrityError):
        run("UPDATE students SET room_id = 9999 WHERE id = 1")


def test_composite_primary_key_of_the_junction_table():
    pk = inspect(engine).get_pk_constraint("room_facilities")
    assert pk["constrained_columns"] == ["room_id", "facility_id"]
    with pytest.raises(IntegrityError):
        run("INSERT INTO room_facilities (room_id, facility_id, position) "
            "SELECT room_id, facility_id, 9 FROM room_facilities LIMIT 1")


def test_users_have_a_single_column_primary_key():
    assert inspect(engine).get_pk_constraint("users")["constrained_columns"] == ["id"]


# ---------------- referential actions ----------------

def test_on_delete_cascade_removes_children(student_client):
    # student_client logged in, so a session row exists for user 2 (Rahul)
    assert one("SELECT COUNT(*) FROM sessions WHERE user_id = 2") == 1
    assert one("SELECT COUNT(*) FROM students WHERE user_id = 2") == 1
    assert one("SELECT COUNT(*) FROM complaints WHERE student_id = 1") == 1

    run("DELETE FROM users WHERE id = 2")          # ONE delete

    assert one("SELECT COUNT(*) FROM sessions WHERE user_id = 2") == 0
    assert one("SELECT COUNT(*) FROM students WHERE user_id = 2") == 0
    assert one("SELECT COUNT(*) FROM complaints WHERE student_id = 1") == 0
    assert one("SELECT COUNT(*) FROM users") == 6   # only that one user disappeared


def test_on_delete_set_null_keeps_the_log(anon):
    anon.post("/api/auth/login", json={"email": "student@demo.com", "password": "wrong-pass-1"})
    assert one("SELECT user_id FROM security_events WHERE event_type = 'failed_login'") == 2

    run("DELETE FROM users WHERE id = 2")

    # the event is still there, but it no longer points to the deleted user
    assert one("SELECT COUNT(*) FROM security_events WHERE event_type = 'failed_login'") == 1
    assert one("SELECT user_id FROM security_events WHERE event_type = 'failed_login'") is None


# ---------------- triggers ----------------

def test_trigger_blocks_insert_into_a_full_room():
    add_user_and_student("raw1@demo.com", "A-101")             # A-101 had 1 of 2, now 2 of 2
    with pytest.raises(IntegrityError) as error:
        add_user_and_student("raw2@demo.com", "A-101")
    assert "Room is full (database rule)" in str(error.value)


def test_trigger_blocks_moving_into_a_full_room():
    run("UPDATE students SET room_id = (SELECT id FROM rooms WHERE code = 'B-201') WHERE id = 6")   # B-201 has 1 bed
    with pytest.raises(IntegrityError) as error:
        run("UPDATE students SET room_id = (SELECT id FROM rooms WHERE code = 'B-201') WHERE id = 5")
    assert "Room is full (database rule)" in str(error.value)
    assert one("SELECT code FROM rooms WHERE id = (SELECT room_id FROM students WHERE id = 5)") == "B-202"


def test_trigger_allows_valid_moves():
    run("UPDATE students SET room_id = (SELECT id FROM rooms WHERE code = 'C-302') WHERE id = 6")
    run("UPDATE students SET room_id = (SELECT id FROM rooms WHERE code = 'C-302') WHERE id = 6")   # same room again
    assert one("SELECT occupied FROM v_room_occupancy WHERE code = 'C-302'") == 1


def test_trigger_blocks_shrinking_a_room_below_its_students():
    run("UPDATE students SET room_id = (SELECT id FROM rooms WHERE code = 'A-103') WHERE id = 6")   # 2 students in A-103
    with pytest.raises(IntegrityError) as error:
        run("UPDATE rooms SET capacity = 1 WHERE code = 'A-103'")
    assert "Capacity is lower" in str(error.value)
    run("UPDATE rooms SET capacity = 2 WHERE code = 'A-103'")                                     # 2 is fine


def test_trigger_blocks_deleting_an_occupied_room():
    with pytest.raises(IntegrityError) as error:
        run("DELETE FROM rooms WHERE code = 'A-101'")
    assert "Room still has students" in str(error.value)
    run("DELETE FROM rooms WHERE code = 'A-102'")              # an empty room can go
    assert one("SELECT COUNT(*) FROM rooms WHERE code = 'A-102'") == 0


def test_database_refuses_even_when_the_python_check_is_missing(admin_client, monkeypatch):
    # Defense in depth: pretend there is a bug in Python and the capacity check is gone.
    # The trigger still protects the data, and the API answers with a clean 409 (not a crash).
    body = {"course": "MCA", "year": "1st Year", "contact": ""}
    assert admin_client.put("/api/admin/students/6", json={"full_name": "Ananya Iyer", "room_code": "B-201", **body}).status_code == 200

    def sloppy_assign(db, student, room_code):
        from app.models import Room
        student.room_id = db.query(Room).filter(Room.code == room_code).first().id   # no capacity check!

    monkeypatch.setattr("app.routers.admin_students.assign_room", sloppy_assign)
    monkeypatch.setattr("app.services.student_service.assign_room", sloppy_assign)

    response = admin_client.put("/api/admin/students/5", json={"full_name": "Karan Singh", "room_code": "B-201", **body})
    assert response.status_code == 409
    assert one("SELECT code FROM rooms WHERE id = (SELECT room_id FROM students WHERE id = 5)") == "B-202"

    response = admin_client.post("/api/admin/students", json={
        "full_name": "New Person", "email": "newperson@demo.com", "password": "Strong-Pass-1",
        "course": "BCA", "year": "1st Year", "room_code": "B-201"})
    assert response.status_code == 409
    assert one("SELECT COUNT(*) FROM users WHERE email = 'newperson@demo.com'") == 0     # nothing half-created


# ---------------- views ----------------

def test_room_occupancy_view():
    result = {r[0]: r[1:] for r in rows("SELECT code, capacity, occupied, free_beds FROM v_room_occupancy")}
    assert result["A-101"] == [2, 1, 1]
    assert result["A-102"] == [2, 0, 2]          # empty room still appears (LEFT JOIN)
    assert result["B-201"] == [1, 0, 1]
    assert len(result) == 8


def test_view_follows_the_data():
    run("UPDATE students SET room_id = (SELECT id FROM rooms WHERE code = 'A-102') WHERE id = 6")
    assert rows("SELECT occupied, free_beds FROM v_room_occupancy WHERE code = 'A-102'") == [[1, 1]]


def test_complaint_summary_view():
    result = {r[0]: r[1:] for r in rows("SELECT category, total, pending, in_progress, resolved FROM v_complaint_summary")}
    assert result["Electrical"] == [1, 1, 0, 0]
    assert result["Plumbing"] == [1, 0, 1, 0]
    assert result["Cleaning"] == [1, 0, 0, 1]
    assert sum(r[0] for r in result.values()) == 5


def test_views_and_triggers_exist_and_can_be_installed_twice():
    install_db_objects(engine)
    install_db_objects(engine)                     # no error: it is safe to run again
    names = {r[0] for r in rows("SELECT name FROM sqlite_master WHERE type IN ('view', 'trigger')")}
    assert set(VIEWS) <= names
    assert set(TRIGGERS) <= names


# ---------------- normalization: facilities in their own tables ----------------

def test_rooms_table_has_no_multivalued_column():
    columns = [c["name"] for c in inspect(engine).get_columns("rooms")]
    assert "facilities" not in columns
    assert {"facilities", "room_facilities"} <= set(inspect(engine).get_table_names())


def test_each_facility_name_is_stored_once():
    assert one("SELECT COUNT(*) FROM facilities WHERE name = 'WiFi'") == 1
    assert one("SELECT COUNT(*) FROM room_facilities rf JOIN facilities f ON f.id = rf.facility_id WHERE f.name = 'WiFi'") == 8
    assert one("SELECT COUNT(*) FROM facilities") == 3            # AC, WiFi, TV


def test_facilities_are_reused_and_keep_their_order(admin_client):
    created = admin_client.post("/api/admin/rooms", json={
        "code": "E-501", "block": "E", "floor": "5th", "capacity": 2, "facilities": "wifi, Gym, WIFI, tv"})
    assert created.status_code == 201
    assert created.json()["facilities"] == ["WiFi", "Gym", "TV"]      # reused names, no duplicate, order kept
    assert one("SELECT COUNT(*) FROM facilities") == 4               # only "Gym" is new


def test_editing_and_deleting_a_room_updates_the_junction_table(admin_client):
    room = [r for r in admin_client.get("/api/admin/rooms").json() if r["code"] == "A-102"][0]
    body = {"code": "A-102", "block": "A", "floor": "1st Floor", "capacity": 2, "facilities": "TV"}
    assert admin_client.put("/api/admin/rooms/" + str(room["id"]), json=body).json()["facilities"] == ["TV"]
    assert one("SELECT COUNT(*) FROM room_facilities WHERE room_id = :r", r=room["id"]) == 1

    assert admin_client.delete("/api/admin/rooms/" + str(room["id"])).status_code == 200
    assert one("SELECT COUNT(*) FROM room_facilities WHERE room_id = :r", r=room["id"]) == 0   # cascade
    assert one("SELECT COUNT(*) FROM facilities WHERE name = 'TV'") == 1                        # the facility stays


# ---------------- indexes ----------------

def test_expected_indexes_exist():
    complaint_indexes = {i["name"]: i["column_names"] for i in inspect(engine).get_indexes("complaints")}
    assert complaint_indexes["ix_complaints_student_id"] == ["student_id"]
    assert complaint_indexes["ix_complaints_status_created"] == ["status", "created_at"]      # composite
    assert "ix_students_room_id" in {i["name"] for i in inspect(engine).get_indexes("students")}
    assert "ix_users_email" in {i["name"] for i in inspect(engine).get_indexes("users")}


def test_query_planner_uses_the_index():
    plan = rows("EXPLAIN QUERY PLAN SELECT * FROM complaints WHERE student_id = 3")
    assert "USING INDEX ix_complaints_student_id" in plan[0][3]


# ---------------- transactions: ACID ----------------

def test_atomicity_all_or_nothing():
    with pytest.raises(IntegrityError):
        with engine.begin() as conn:                 # engine.begin() = BEGIN ... COMMIT (or ROLLBACK on error)
            conn.execute(text("UPDATE rooms SET capacity = 3 WHERE code = 'A-102'"))      # step 1 is fine
            conn.execute(text("UPDATE rooms SET capacity = 99 WHERE code = 'A-103'"))     # step 2 breaks the CHECK
    assert one("SELECT capacity FROM rooms WHERE code = 'A-102'") == 2                    # step 1 was undone too


def test_atomicity_with_the_orm_session():
    from app.models import Room
    db = SessionLocal()
    db.add(Room(code="Z-900", block="Z", floor="9th", capacity=2))
    db.flush()
    assert db.query(Room).filter(Room.code == "Z-900").count() == 1      # visible inside the transaction
    db.rollback()
    db.close()
    assert one("SELECT COUNT(*) FROM rooms WHERE code = 'Z-900'") == 0


def test_consistency_after_failed_changes():
    with pytest.raises(IntegrityError):
        run("UPDATE rooms SET capacity = 0 WHERE code = 'A-102'")
    assert one("PRAGMA integrity_check") == "ok"
    assert rows("PRAGMA foreign_key_check") == []
    assert one("SELECT COUNT(*) FROM v_room_occupancy WHERE occupied > capacity") == 0


def test_isolation_uncommitted_work_is_invisible():
    a = sqlite3.connect(TEST_DB, timeout=0.5, isolation_level=None)
    b = sqlite3.connect(TEST_DB, timeout=0.5, isolation_level=None)
    try:
        a.execute("BEGIN")
        a.execute("UPDATE rooms SET capacity = 5 WHERE code = 'A-102'")
        assert a.execute("SELECT capacity FROM rooms WHERE code = 'A-102'").fetchone()[0] == 5
        assert b.execute("SELECT capacity FROM rooms WHERE code = 'A-102'").fetchone()[0] == 2    # B cannot see it
        a.execute("COMMIT")
        assert b.execute("SELECT capacity FROM rooms WHERE code = 'A-102'").fetchone()[0] == 5    # now it can
    finally:
        a.close()
        b.close()


def test_locking_a_second_writer_has_to_wait():
    a = sqlite3.connect(TEST_DB, timeout=0.5, isolation_level=None)
    b = sqlite3.connect(TEST_DB, timeout=0.2, isolation_level=None)
    try:
        a.execute("BEGIN IMMEDIATE")                 # A takes the write lock
        with pytest.raises(sqlite3.OperationalError) as error:
            b.execute("UPDATE rooms SET capacity = 2 WHERE code = 'B-201'")
        assert "locked" in str(error.value)
        a.execute("ROLLBACK")
        b.execute("UPDATE rooms SET capacity = 1 WHERE code = 'B-201'")     # works after the lock is gone
    finally:
        a.close()
        b.close()


def test_durability_committed_data_survives_a_new_connection():
    run("UPDATE rooms SET floor = 'Renovated floor' WHERE code = 'A-102'")
    engine.dispose()                                  # close every connection
    assert one("SELECT floor FROM rooms WHERE code = 'A-102'") == "Renovated floor"


# ---------------- the SQL practice file ----------------

def read_queries():
    path = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "scripts", "sql", "queries.sql")
    parts = re.split(r"(?m)^-- (Q\d+) \| ", open(path, encoding="utf-8").read())[1:]
    result = {}
    for i in range(0, len(parts), 2):
        lines = parts[i + 1].splitlines()
        sql = "\n".join(l for l in lines[1:] if not l.strip().startswith("--")).strip().rstrip(";")
        result[parts[i]] = sql
    return result


def test_every_query_in_the_sql_file_runs():
    queries = read_queries()
    assert len(queries) == 26
    for qid, sql in queries.items():
        assert sql.upper().startswith("SELECT"), qid           # the file is read-only on purpose
        rows(sql)                                              # must not raise


def test_some_query_answers():
    q = read_queries()
    assert [r[0] for r in rows(q["Q8"])] == ["S006"]                      # student without a room
    assert rows(q["Q12"]) == [["1st Year", 2], ["2nd Year", 2]]          # GROUP BY ... HAVING
    assert rows(q["Q18"]) == [[1], [2], [4]]                             # UNION
    assert rows(q["Q19"]) == [[1]]                                       # INTERSECT
    assert rows(q["Q20"]) == [[2]]                                       # EXCEPT
    assert [r[0] for r in rows(q["Q17"])] == ["A-102", "B-201", "C-302"]  # NOT EXISTS: empty rooms
    assert rows(q["Q10"])[0][:2] == [8, 17]                              # 8 rooms, 17 beds


# ---------------- backup and recovery ----------------

def test_backup_and_restore(tmp_path):
    db_file = str(tmp_path / "live.db")
    copy_database(TEST_DB, db_file)                                       # a working copy to play with

    backup_file = make_backup(db_file, str(tmp_path / "backups"))
    assert os.path.exists(backup_file) and os.path.basename(backup_file).startswith("hostelhub_")

    live = sqlite3.connect(db_file)
    live.execute("DELETE FROM complaints")
    live.commit()
    assert live.execute("SELECT COUNT(*) FROM complaints").fetchone()[0] == 0     # disaster
    live.close()

    restore_backup(backup_file, db_file)
    restored = sqlite3.connect(db_file)
    assert restored.execute("SELECT COUNT(*) FROM complaints").fetchone()[0] == 5
    assert restored.execute("SELECT COUNT(*) FROM users").fetchone()[0] == 7
    restored.close()


def test_restore_of_a_missing_file_fails_clearly(tmp_path):
    with pytest.raises(FileNotFoundError):
        restore_backup(str(tmp_path / "nothing.db"), str(tmp_path / "x.db"))


def test_backup_script_reads_the_sqlite_path():
    assert sqlite_path_from_url("sqlite:////tmp/a.db") == "/tmp/a.db"
    with pytest.raises(ValueError):
        sqlite_path_from_url("postgresql+psycopg2://u:p@localhost/db")
