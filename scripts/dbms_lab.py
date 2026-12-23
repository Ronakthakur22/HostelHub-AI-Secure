# ================================================
# dbms_lab.py - a guided DBMS demo that prints REAL results
#
#   python scripts/dbms_lab.py
#
# It builds a temporary SQLite database with the demo data (your real database is
# not touched), then shows: keys, constraints, triggers, joins, ACID transactions,
# isolation and locking, indexes (EXPLAIN), cascades and backup/restore.
# The output is also saved to docs/DBMS_LAB_OUTPUT.md
# ================================================

import os
import re
import sqlite3
import sys
from datetime import datetime

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)

LAB_DB = os.path.join(ROOT, "dbms_lab_tmp.db")
BACKUP_DB = os.path.join(ROOT, "dbms_lab_backup_tmp.db")
os.environ["DATABASE_URL"] = "sqlite:///" + LAB_DB
os.environ["BCRYPT_ROUNDS"] = "4"
os.environ["DEMO_ADMIN_PASSWORD"] = "Admin-Lab-123"
os.environ["DEMO_STUDENT_PASSWORD"] = "Student-Lab-123"

from app.database import SessionLocal, create_tables     # noqa: E402
from scripts.backup_db import copy_database              # noqa: E402
from scripts.seed_demo_data import seed_all              # noqa: E402

output_lines = []


def say(text=""):
    print(text)
    output_lines.append(text)


def heading(title):
    say("")
    say("=" * 78)
    say(title)
    say("=" * 78)


def table(headers, rows, limit=15):
    rows = [["NULL" if v is None else str(v) for v in row] for row in rows]
    shown = rows[:limit]
    widths = [len(h) for h in headers]
    for row in shown:
        for i, value in enumerate(row):
            widths[i] = max(widths[i], len(value))
    say("  " + " | ".join(h.ljust(widths[i]) for i, h in enumerate(headers)))
    say("  " + "-+-".join("-" * w for w in widths))
    for row in shown:
        say("  " + " | ".join(v.ljust(widths[i]) for i, v in enumerate(row)))
    extra = len(rows) - len(shown)
    say("  (%d row%s%s)" % (len(rows), "" if len(rows) == 1 else "s",
                           ", %d more not shown" % extra if extra > 0 else ""))


def connect(timeout=5):
    # isolation_level=None means "autocommit": WE write BEGIN / COMMIT / ROLLBACK ourselves
    con = sqlite3.connect(LAB_DB, timeout=timeout, isolation_level=None)
    con.execute("PRAGMA foreign_keys = ON")       # SQLite checks foreign keys only when asked
    return con


def query(con, sql, params=()):
    cursor = con.execute(sql, params)
    headers = [d[0] for d in cursor.description] if cursor.description else []
    return headers, cursor.fetchall()


def show(con, sql, params=(), limit=15):
    headers, rows = query(con, sql, params)
    table(headers, rows, limit)


def value(con, sql, params=()):
    return con.execute(sql, params).fetchone()[0]


def attempt(con, label, sql, params=()):
    # runs a statement that SHOULD be refused by the database
    try:
        con.execute(sql, params)
        say("  [ALLOWED ] " + label)
    except sqlite3.Error as error:
        say("  [REFUSED ] %s\n             -> %s" % (label, error))


# ----------------------------------------------------------------------------

def part_schema(con):
    heading("PART 1. The schema: tables, views, indexes, triggers")
    say("Everything the database contains (from the sqlite_master catalog):")
    show(con, "SELECT type, name, tbl_name AS on_table FROM sqlite_master "
              "WHERE name NOT LIKE 'sqlite_%' ORDER BY type, name", limit=80)

    say("\nDDL (Data Definition Language): the CREATE TABLE statements really stored in the database")
    for name in ("rooms", "room_facilities", "complaints"):
        say("\n-- " + name)
        say(value(con, "SELECT sql FROM sqlite_master WHERE type='table' AND name=?", (name,)))

    say("\nColumns of the students table (pk = part of the PRIMARY KEY, notnull = NOT NULL):")
    show(con, "SELECT name, type, \"notnull\", pk FROM pragma_table_info('students')")

    say("\nForeign keys of the students table (what each column points to, and the ON DELETE action):")
    show(con, "SELECT \"from\" AS column_name, \"table\" AS references_table, \"to\" AS references_column, "
              "on_delete FROM pragma_foreign_key_list('students')")

    say("\nForeign keys of room_facilities (a junction table with a COMPOSITE primary key):")
    show(con, "SELECT \"from\" AS column_name, \"table\" AS references_table, on_delete "
              "FROM pragma_foreign_key_list('room_facilities')")


def part_queries(con):
    heading("PART 2. SQL queries (scripts/sql/queries.sql)")
    text = open(os.path.join(ROOT, "scripts", "sql", "queries.sql"), encoding="utf-8").read()
    parts = re.split(r"(?m)^-- (Q\d+) \| ", text)[1:]
    for i in range(0, len(parts), 2):
        qid, body = parts[i], parts[i + 1]
        lines = body.splitlines()
        sql = "\n".join(l for l in lines[1:] if not l.strip().startswith("--")).strip()
        say("")
        say("%s | %s" % (qid, lines[0].strip()))
        say("  " + sql.replace("\n", "\n  "))
        show(con, sql.rstrip(";"), limit=8)


def part_dml(con):
    heading("PART 3. DML inside a transaction (TCL: BEGIN / ROLLBACK / COMMIT)")
    say("rooms before:      " + str(value(con, "SELECT COUNT(*) FROM rooms")))
    con.execute("BEGIN")
    con.execute("INSERT INTO rooms (code, block, floor, capacity) VALUES ('D-401', 'D', '4th Floor', 4)")
    con.execute("UPDATE rooms SET capacity = 3 WHERE code = 'A-102'")
    con.execute("DELETE FROM rooms WHERE code = 'C-302'")
    say("inside the transaction (INSERT + UPDATE + DELETE done, not saved yet):")
    say("  rooms now:       " + str(value(con, "SELECT COUNT(*) FROM rooms")) +
        " | A-102 capacity = " + str(value(con, "SELECT capacity FROM rooms WHERE code='A-102'")))
    con.execute("ROLLBACK")
    say("after ROLLBACK:   " + str(value(con, "SELECT COUNT(*) FROM rooms")) +
        " | A-102 capacity = " + str(value(con, "SELECT capacity FROM rooms WHERE code='A-102'")) +
        "   (everything was undone)")


def part_constraints(con):
    heading("PART 4. Integrity constraints: the database refuses wrong data")
    say("Each statement below is WRONG on purpose. The database itself says no (Python is not involved).\n")
    attempt(con, "CHECK        : room with capacity 0",
            "INSERT INTO rooms (code, block, floor, capacity) VALUES ('X-1', 'X', '1st', 0)")
    attempt(con, "CHECK        : user with role 'superuser'",
            "UPDATE users SET role = 'superuser' WHERE email = 'student@demo.com'")
    attempt(con, "CHECK        : complaint priority 'Urgent'",
            "UPDATE complaints SET priority = 'Urgent' WHERE id = 1")
    attempt(con, "CHECK (2 cols): resolved_at filled but status is Pending",
            "UPDATE complaints SET resolved_at = '2025-01-01 10:00:00' WHERE id = 1")
    attempt(con, "CHECK        : contact number with 5 digits",
            "UPDATE students SET contact = '12345' WHERE id = 1")
    attempt(con, "UNIQUE       : second account with the same email",
            "INSERT INTO users (full_name, email, password_hash, role) VALUES ('Copy', 'student@demo.com', 'x', 'student')")
    attempt(con, "NOT NULL     : room without a code",
            "INSERT INTO rooms (block, floor, capacity) VALUES ('X', '1st', 2)")
    attempt(con, "FOREIGN KEY  : student that belongs to a user that does not exist",
            "INSERT INTO students (user_id, student_code, course, year, contact) VALUES (9999, 'S900', 'BCA', '1st Year', '')")
    attempt(con, "FOREIGN KEY  : complaint of a student that does not exist",
            "INSERT INTO complaints (student_id, category, priority, status, description) VALUES (9999, 'WiFi', 'Low', 'Pending', 'x')")
    attempt(con, "PRIMARY KEY  : the same (room, facility) pair twice in the junction table",
            "INSERT INTO room_facilities (room_id, facility_id, position) SELECT room_id, facility_id, 5 FROM room_facilities LIMIT 1")

    say("\nTriggers (rules that need more than a simple CHECK):")
    attempt(con, "TRIGGER      : Ananya takes the only bed of B-201 (capacity 1). This is fine",
            "UPDATE students SET room_id = (SELECT id FROM rooms WHERE code='B-201') WHERE id = 6")
    attempt(con, "TRIGGER      : Karan also wants B-201, which is now full",
            "UPDATE students SET room_id = (SELECT id FROM rooms WHERE code='B-201') WHERE id = 5")
    say("                 (back to normal: Ananya leaves B-201, then joins A-103 which has 3 beds)")
    con.execute("UPDATE students SET room_id = NULL WHERE id = 6")
    con.execute("UPDATE students SET room_id = (SELECT id FROM rooms WHERE code='A-103') WHERE id = 6")
    attempt(con, "TRIGGER      : shrink A-103 to capacity 1 while 2 students live there",
            "UPDATE rooms SET capacity = 1 WHERE code = 'A-103'")
    attempt(con, "TRIGGER      : delete room A-101 that still has a student",
            "DELETE FROM rooms WHERE code = 'A-101'")
    con.execute("UPDATE students SET room_id = NULL WHERE id = 6")
    say("\nAnanya is back to 'no room', so the demo data is the same as before:")
    show(con, "SELECT code, capacity, occupied, free_beds FROM v_room_occupancy WHERE code IN ('B-201', 'A-103') ORDER BY code")


def part_cascade(con):
    heading("PART 5. Referential actions: ON DELETE CASCADE")
    say("Deleting ONE user row. The database removes the student row and the complaints by itself.\n")

    def counts():
        return [value(con, "SELECT COUNT(*) FROM " + t) for t in ("users", "students", "complaints")]

    say("before          users, students, complaints = %s" % counts())
    con.execute("BEGIN")
    con.execute("DELETE FROM users WHERE email = 'student@demo.com'")
    say("after DELETE    users, students, complaints = %s   (Rahul, his profile and his complaint are gone)" % counts())
    con.execute("ROLLBACK")
    say("after ROLLBACK  users, students, complaints = %s" % counts())


def part_acid(con):
    heading("PART 6. Transactions and ACID")

    say("\nA = ATOMICITY (all or nothing)")
    con.execute("BEGIN")
    con.execute("UPDATE rooms SET capacity = 3 WHERE code = 'A-101'")
    say("  step 1 ok:   A-101 capacity is now " + str(value(con, "SELECT capacity FROM rooms WHERE code='A-101'")))
    attempt(con, "step 2:      capacity 99 breaks the CHECK constraint",
            "UPDATE rooms SET capacity = 99 WHERE code = 'A-102'")
    con.execute("ROLLBACK")
    say("  ROLLBACK:    A-101 capacity is back to " + str(value(con, "SELECT capacity FROM rooms WHERE code='A-101'")) +
        "  (step 1 was undone too)")

    say("\nC = CONSISTENCY (rules always hold)")
    say("  PRAGMA integrity_check      -> " + str(value(con, "PRAGMA integrity_check")))
    say("  foreign key violations      -> " + str(len(con.execute("PRAGMA foreign_key_check").fetchall())))
    say("  rooms over capacity         -> " + str(value(con,
        "SELECT COUNT(*) FROM v_room_occupancy WHERE occupied > capacity")))

    say("\nI = ISOLATION (one transaction does not see another one's unfinished work)")
    a, b = connect(), connect()
    a.execute("BEGIN")
    a.execute("UPDATE rooms SET capacity = 5 WHERE code = 'A-102'")
    say("  connection A (not committed yet) sees capacity = " + str(value(a, "SELECT capacity FROM rooms WHERE code='A-102'")))
    say("  connection B                     sees capacity = " + str(value(b, "SELECT capacity FROM rooms WHERE code='A-102'")) + "   <- old value")
    a.execute("COMMIT")
    say("  after A does COMMIT, B sees      capacity = " + str(value(b, "SELECT capacity FROM rooms WHERE code='A-102'")))
    a.execute("UPDATE rooms SET capacity = 2 WHERE code = 'A-102'")     # put it back
    a.close()
    b.close()

    say("\nLOCKING (two writers at the same time)")
    a, b = connect(), connect(timeout=0.3)
    a.execute("BEGIN IMMEDIATE")                       # A takes the write lock
    a.execute("UPDATE rooms SET capacity = 2 WHERE code = 'A-102'")
    attempt(b, "connection B tries to write while A holds the lock",
            "UPDATE rooms SET capacity = 2 WHERE code = 'B-201'")
    a.execute("ROLLBACK")
    a.close()
    b.close()

    say("\nD = DURABILITY (committed data survives)")
    first = connect()
    first.execute("BEGIN")
    first.execute("UPDATE rooms SET floor = '1st Floor (renovated)' WHERE code = 'A-102'")
    first.execute("COMMIT")
    first.close()                                      # connection closed completely
    second = connect()                                 # a brand new connection
    say("  after closing and re-opening the database: floor = " +
        str(value(second, "SELECT floor FROM rooms WHERE code='A-102'")))
    second.execute("UPDATE rooms SET floor = '1st Floor' WHERE code = 'A-102'")
    second.close()


def part_index(con):
    heading("PART 7. Indexes: EXPLAIN QUERY PLAN")
    say("An index is like the index at the end of a book. The database jumps to the right page")
    say("instead of reading every row (SCAN). SQLite prints which way it will use.\n")

    def plan(label, sql):
        # a NEW connection every time: Python caches prepared statements, and a cached
        # EXPLAIN would still show the plan from before the index was dropped
        fresh = sqlite3.connect(LAB_DB)
        rows = fresh.execute("EXPLAIN QUERY PLAN " + sql).fetchall()
        fresh.close()
        say("  %-34s -> %s" % (label, "; ".join(r[3] for r in rows)))

    q1 = "SELECT * FROM complaints WHERE student_id = 3"
    q2 = "SELECT * FROM complaints WHERE status = 'Pending' ORDER BY created_at"
    q3 = "SELECT * FROM users WHERE email = 'priya@demo.com'"
    say("WITH the indexes:")
    plan("complaints by student_id", q1)
    plan("complaints by status + date", q2)
    plan("users by email (UNIQUE index)", q3)

    con.execute("DROP INDEX ix_complaints_student_id")
    con.execute("DROP INDEX ix_complaints_status_created")
    say("\nAfter DROP INDEX:")
    plan("complaints by student_id", q1)
    plan("complaints by status + date", q2)

    con.execute("CREATE INDEX ix_complaints_student_id ON complaints (student_id)")
    con.execute("CREATE INDEX ix_complaints_status_created ON complaints (status, created_at)")
    say("\nIndexes created again. Trade-off: indexes make reads faster but every INSERT/UPDATE must also update them.")


def part_backup(con):
    heading("PART 8. Backup and recovery")
    con.close()
    copy_database(LAB_DB, BACKUP_DB)
    say("1. backup file created (sqlite backup API): " + os.path.basename(BACKUP_DB))

    con = connect()
    con.execute("DELETE FROM complaints")
    say("2. disaster! all complaints deleted:  complaints = " + str(value(con, "SELECT COUNT(*) FROM complaints")))
    con.close()

    copy_database(BACKUP_DB, LAB_DB)
    con = connect()
    say("3. restored from the backup:          complaints = " + str(value(con, "SELECT COUNT(*) FROM complaints")))
    con.close()


def main():
    for path in (LAB_DB, BACKUP_DB):
        if os.path.exists(path):
            os.remove(path)

    create_tables()                       # tables + views + triggers, exactly like the real app
    db = SessionLocal()
    seed_all(db)
    db.close()

    say("HostelHub DBMS lab")
    say("Run on " + datetime.now().strftime("%d %B %Y, %H:%M") + " | SQLite " + sqlite3.sqlite_version)
    say("Database: temporary copy with the demo data (your real database is not used)")

    con = connect()
    part_schema(con)
    part_queries(con)
    part_dml(con)
    part_constraints(con)
    part_cascade(con)
    part_acid(con)
    part_index(con)
    part_backup(con)
    say("\nEnd of lab.")

    with open(os.path.join(ROOT, "docs", "DBMS_LAB_OUTPUT.md"), "w", encoding="utf-8") as f:
        f.write("# DBMS lab output\n\n_Real output of `python scripts/dbms_lab.py`. Nothing is edited by hand._\n\n```text\n")
        f.write("\n".join(output_lines) + "\n```\n")

    for path in (LAB_DB, BACKUP_DB):
        if os.path.exists(path):
            os.remove(path)


if __name__ == "__main__":
    main()
