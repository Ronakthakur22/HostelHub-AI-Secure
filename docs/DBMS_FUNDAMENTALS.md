# DBMS fundamentals in HostelHub

This file explains every Database Management System (DBMS) topic used in the project, **where it is in the code, and how to see it working**.
Everything marked with a command can be run on your own computer.

## 1. Did the project already have DBMS fundamentals?

Partly. The basics were there but hidden inside the Python code. Now they are explicit, visible and tested.

| Topic | Before | Now |
|---|---|---|
| Primary keys, foreign keys, UNIQUE, NOT NULL | Yes (in the models) | Same, now explained and tested with raw SQL |
| Referential actions (CASCADE, SET NULL) | Yes (in the models) | Demonstrated in the lab and tested |
| Transactions (commit / rollback) | Yes (used in routes) | ACID demonstrated with real output |
| **CHECK constraints** (domain integrity) | **No** (rules existed only in Python) | **Added** (12 constraints) |
| **Normalization** | **No.** `rooms.facilities` was text like `"AC,WiFi"` (breaks 1NF) | **Fixed.** Facilities moved to their own tables (many-to-many) |
| **Composite primary key / junction table** | No | **Added** (`room_facilities`) |
| **Indexes** | Only single-column ones | **Added** composite and foreign-key indexes + `EXPLAIN` demo |
| **Views** | No | **Added** (2 views) |
| **Triggers** | No | **Added** (4 triggers, SQLite) |
| **Raw SQL** (joins, GROUP BY, HAVING, subqueries) | No | **Added**: 26 practice queries + the *DB Reports* page |
| **Concurrency / locking demo** | No | **Added** to the lab |
| **Backup and recovery** | No | **Added** (`scripts/backup_db.py`) |
| Documentation of all this | No | This file |

**One internal change you should know about:** facilities are now stored in two new tables (`facilities`, `room_facilities`) instead of one text column.
The pages and API behave exactly the same. All 234 earlier tests passed with no change to any test function. Only the shared test setup (`conftest.py`) was extended so that it also installs the views and triggers.

## 2. Where to find each topic

| Topic | Where | How to see it |
|---|---|---|
| Tables, keys, constraints | `app/models/*.py` | `python scripts/dbms_lab.py` (Part 1 and 4) |
| CHECK, UNIQUE, NOT NULL, FK refused by the DB | `app/models/*.py` | lab Part 4, `tests/test_dbms.py` |
| Views and triggers | `app/db_extras.py` | lab Part 4, **Admin → DB Reports** |
| SQL practice (26 queries) | `scripts/sql/queries.sql` | lab Part 2, or paste into any SQLite tool |
| SQL inside the app | `app/services/reports.py` | **Admin → DB Reports** (shows the SQL and its result) |
| ACID, isolation, locking | `scripts/dbms_lab.py` Part 6 | `python scripts/dbms_lab.py` |
| Indexes | `app/models/*.py` | lab Part 7 (SCAN vs SEARCH) |
| Cascade deletes | models (`ondelete=`) | lab Part 5 |
| Backup and restore | `scripts/backup_db.py` | lab Part 8, or `python scripts/backup_db.py` |
| Real output of everything | `docs/DBMS_LAB_OUTPUT.md` | open the file |

## 3. Data modelling

### Entities and relationships

| Relationship | Type | How it is stored |
|---|---|---|
| USERS — STUDENTS | one-to-one (a user *may* have a student profile; admins do not) | `students.user_id` is a FOREIGN KEY and also UNIQUE |
| ROOMS — STUDENTS | one-to-many (a room has many students; a student has at most one room) | `students.room_id` (can be NULL = no room yet) |
| STUDENTS — COMPLAINTS | one-to-many | `complaints.student_id` |
| **ROOMS — FACILITIES** | **many-to-many** (a room has many facilities, a facility is in many rooms) | **junction table** `room_facilities(room_id, facility_id)` |
| USERS — SESSIONS | one-to-many | `sessions.user_id` |
| USERS — SECURITY_EVENTS / AUDIT_LOGS | one-to-many, optional | `user_id` can be NULL (`ON DELETE SET NULL`) |

The ER diagram is in `docs/DATABASE.md`.

### Relational schema (PK = primary key, FK = foreign key)

```
USERS(id PK, full_name, email UNIQUE, password_hash, role, is_active, created_at)
STUDENTS(id PK, user_id FK→USERS UNIQUE, student_code UNIQUE, course, year, contact, join_date, room_id FK→ROOMS)
ROOMS(id PK, code UNIQUE, block, floor, capacity)
FACILITIES(id PK, name UNIQUE)
ROOM_FACILITIES(room_id FK→ROOMS, facility_id FK→FACILITIES, position)      PK = (room_id, facility_id)
COMPLAINTS(id PK, student_id FK→STUDENTS, category, priority, status, description,
           admin_response, created_at, updated_at, resolved_at)
NOTICES(id PK, title, body, pinned, audience, posted_by, created_at)
MESS_MENU(id PK, day UNIQUE, breakfast, lunch, snacks, dinner)
KNOWLEDGE_DOCS(id PK, title, category, content, access_level)
SESSIONS(id PK, token_hash UNIQUE, user_id FK→USERS, created_at, expires_at)
SECURITY_EVENTS(id PK, event_type, severity, user_id FK→USERS, ip, detail, risk_score, created_at)
AUDIT_LOGS(id PK, user_id FK→USERS, actor_name, action, target, created_at)
```

## 4. Keys

| Key type | Meaning | Example here |
|---|---|---|
| Super key | Any set of columns that identifies a row | `{id, email}` in USERS |
| Candidate key | A *minimal* super key | USERS: `{id}` and `{email}`. STUDENTS: `{id}`, `{user_id}`, `{student_code}`. ROOMS: `{id}`, `{code}` |
| Primary key | The candidate key we chose | `id` in every table |
| Alternate key | Candidate keys that were not chosen (kept UNIQUE) | `email`, `student_code`, `rooms.code` |
| Foreign key | A column that points to a primary key of another table | `complaints.student_id → students.id` |
| Composite key | A key made of two or more columns | `room_facilities(room_id, facility_id)` |
| Surrogate key | A meaningless number made only to be the key | `id` |

**Why `id` and not `email` or room `code` as the primary key?** An email can change, and an admin can rename a room code.
If those were primary keys, every foreign key pointing to them would also have to change. A surrogate `id` never changes.

## 5. Integrity constraints

| Kind | Rule | Where it is enforced |
|---|---|---|
| **Entity integrity** | Primary key is never NULL and never repeated | Every table |
| **Referential integrity** | A foreign key must point to an existing row (or be NULL) | `PRAGMA foreign_keys=ON` in `database.py` (SQLite needs this switched on for every connection) |
| **Domain integrity** | A column only accepts valid values (CHECK) | See the table below |
| UNIQUE | No duplicates | `users.email`, `students.student_code`, `rooms.code`, `facilities.name`, `mess_menu.day` ... |
| NOT NULL | A value is required | e.g. `rooms.code`, `users.email` |
| **Business rules** | Rules that need other tables | Triggers (section 8) |

**CHECK constraints (12):**

| Table | Rule |
|---|---|
| users | `role IN ('student', 'admin')` |
| rooms | `capacity BETWEEN 1 AND 6` |
| students | `year IN (...)`, `contact = '' OR LENGTH(contact) = 10` |
| complaints | `priority IN (...)`, `status IN (...)`, **`resolved_at IS NULL OR status = 'Resolved'`** (a rule across two columns) |
| notices | `audience IN ('everyone', 'admin')` |
| mess_menu | `day IN (Monday ... Sunday)` |
| knowledge_docs | `access_level IN ('public', 'admin')` |
| security_events | `severity IN (...)`, `risk_score` between 0 and 100 |

**Referential actions (what happens to child rows when a parent row is deleted):**

| Parent → child | Action | Meaning |
|---|---|---|
| users → students, sessions | `CASCADE` | delete the user, their profile and sessions go too |
| students → complaints | `CASCADE` | delete the student, their complaints go too |
| rooms / facilities → room_facilities | `CASCADE` | link rows disappear with the room (the facility itself stays) |
| users → security_events, audit_logs | `SET NULL` | the log stays, but no longer points to a user |
| rooms → students | `SET NULL` | (a trigger stops deleting a room that still has students) |

**Defense in depth:** the same rule is checked three times: Pydantic (nice message) → service code (`assign_room`) → **the database itself** (CHECK / trigger).
Even a bug in Python, a second server or someone typing SQL cannot store wrong data.

## 6. Normalization

Normalization means arranging data so each fact is stored **once**, which prevents anomalies:

- **Update anomaly:** a fact is stored in many rows, and you change only some of them.
- **Insertion anomaly:** you cannot store one fact without another.
- **Deletion anomaly:** deleting one fact also destroys another.

### The old design (`legacy_frontend/data.js`) had these problems

| Old data | Problem |
|---|---|
| `complaints[].studentName` and `complaints[].room` | They depend on the *student*, not the complaint (complaint → student → name, room). A **transitive dependency** (breaks 3NF). If a student changes room, old complaints still show the old room (update anomaly) |
| `rooms[].occupied` and `rooms[].occupants` | Both can be calculated from the students. **Derived data stored twice**, so it can disagree |
| `students[].room` text + `rooms[].occupants` | The same fact (who lives where) written in two places |
| `rooms[].facilities = ["AC", "WiFi"]` | A list inside one value (**not atomic**, breaks 1NF) |

### The new design

| Normal form | Rule | How HostelHub follows it |
|---|---|---|
| **1NF** | Every value is atomic (no lists inside a cell, no repeating groups) | Facilities are rows in `facilities` and `room_facilities`, not a text list |
| **2NF** | 1NF + no non-key column depends on *part* of a composite key | The only composite key is `room_facilities(room_id, facility_id)`. Its only extra column `position` depends on **both** parts |
| **3NF** | 2NF + no non-key column depends on another non-key column | A complaint stores only `student_id`. Name and room are looked up with a JOIN. `occupied` is counted, and `room_type` is computed from `capacity`. Neither is stored |
| **BCNF** | Every determinant is a candidate key | See below |

**Functional dependencies (FD) and BCNF check:**

| Table | Main functional dependencies | In BCNF? |
|---|---|---|
| USERS | `id → all columns`, `email → all columns` | Yes (`id` and `email` are candidate keys) |
| STUDENTS | `id`, `user_id`, `student_code → all columns` | Yes |
| ROOMS | `id`, `code → all columns` | Yes |
| FACILITIES | `id`, `name → all columns` | Yes |
| ROOM_FACILITIES | `(room_id, facility_id) → position` | Yes |
| COMPLAINTS | `id → all columns` | Yes |
| MESS_MENU | `id`, `day → meals` | Yes |
| SESSIONS | `id`, `token_hash → all columns` | Yes |
| **AUDIT_LOGS** | `id → all`, and also `user_id → actor_name` | **No, on purpose** (see below) |

### Deliberate denormalization (honest list)

- **`audit_logs.actor_name`** repeats the admin's name next to `user_id`. An audit trail must keep *who did it* even if the admin is later renamed or deleted. This breaks 3NF on purpose.
- **`notices.posted_by`** stores a name, not a user id, for the same reason.
- **`students.course`** is free text repeated in many rows. A `courses` table would be cleaner, but nothing else depends on the course, so there is no 3NF violation, only repeated text.
- **`mess_menu`** has four meal columns. They are different attributes (not a repeating group), so it is still 1NF.

**Trade-off:** more tables means more JOINs. That is why the reports use views.

## 7. SQL

| Category | Meaning | In this project |
|---|---|---|
| **DDL** (Data Definition) | `CREATE`, `ALTER`, `DROP` | Models create the tables. `db_extras.py` runs `CREATE VIEW`, `CREATE TRIGGER`. The lab runs `DROP INDEX` / `CREATE INDEX` |
| **DML** (Data Manipulation) | `INSERT`, `UPDATE`, `DELETE` | Lab Part 3. In the app the ORM generates them |
| **DQL** (Query) | `SELECT` | `scripts/sql/queries.sql`, `reports.py` |
| **TCL** (Transaction Control) | `BEGIN`, `COMMIT`, `ROLLBACK` | Lab Part 3 and 6 |
| **DCL** (Data Control) | `GRANT`, `REVOKE` | **Not used.** SQLite has no users or GRANT. Access control is done in the application (roles) |

**What the 26 practice queries cover:**

| Queries | Topic |
|---|---|
| Q1-Q5 | SELECT, WHERE, DISTINCT, ORDER BY, LIMIT, BETWEEN, IN, LIKE |
| Q6-Q9 | INNER JOIN, LEFT JOIN, anti-join, joining 4 tables |
| Q10-Q13 | Aggregates (COUNT, SUM, AVG, MIN, MAX), GROUP BY, HAVING, COUNT DISTINCT |
| Q14-Q17 | Subqueries: IN, scalar, correlated, NOT EXISTS |
| Q18-Q20 | Set operations: UNION, INTERSECT, EXCEPT |
| Q21-Q22 | CASE, conditional aggregation (pivot) |
| Q23-Q24 | Many-to-many JOIN through the junction table |
| Q25 | Window function (`RANK() OVER (PARTITION BY ...)`) |
| Q26 | Querying a view |

**Joins used:** INNER and LEFT. (RIGHT, FULL, CROSS and SELF joins are not needed by this schema. RIGHT and FULL joins are also missing from older SQLite versions.)

**ORM and SQL side by side:**

| SQLAlchemy (Python) | SQL it creates |
|---|---|
| `db.query(Student).filter(Student.room_id == 3).count()` | `SELECT COUNT(*) FROM students WHERE room_id = 3` |
| `db.query(Complaint).filter(Complaint.status == "Pending")` | `SELECT ... FROM complaints WHERE status = 'Pending'` |
| `db.add(room); db.commit()` | `INSERT INTO rooms ...; COMMIT` |
| `db.delete(user)` | `DELETE FROM users WHERE id = ?` |

The ORM sends values as **parameters**, never glued into the SQL text. That is the protection against SQL injection.

## 8. Views and triggers (`app/db_extras.py`)

**View** = a saved SELECT that you use like a table. It stores no data. It runs each time and always shows the current data.

| View | What it shows |
|---|---|
| `v_room_occupancy` | each room with `occupied` and `free_beds` (LEFT JOIN + COUNT + GROUP BY) |
| `v_complaint_summary` | complaints per category split by status (SUM(CASE ...)) |

**Trigger** = code that the database runs automatically before or after INSERT / UPDATE / DELETE.

| Trigger | Rule |
|---|---|
| `trg_students_room_full_insert` | a student cannot be inserted into a full room |
| `trg_students_room_full_update` | a student cannot be moved into a full room |
| `trg_rooms_capacity_not_below_occupancy` | capacity cannot be lower than the number of students inside |
| `trg_rooms_no_delete_when_occupied` | a room with students cannot be deleted |

Why a CHECK is not enough here: a CHECK can only look at the **same row**. "Count the students of this room" needs other rows, so it needs a trigger.

**Limits:** the triggers are written in SQLite syntax, so they are only installed on SQLite. PostgreSQL needs trigger functions in PL/pgSQL. That version is not included. The two views work on both databases.

## 9. Relational algebra and SQL

| Operation | Symbol | SQL | Example |
|---|---|---|---|
| Selection | σ | `WHERE` | Q1: σ year='2nd Year' (students) |
| Projection | π | `SELECT columns` / `DISTINCT` | Q2: π year (students) |
| Join | ⋈ | `JOIN ... ON` | Q6: students ⋈ users ⋈ rooms |
| Rename | ρ | `AS` | `u.full_name AS student` |
| Union | ∪ | `UNION` | Q18 |
| Intersection | ∩ | `INTERSECT` | Q19 |
| Difference | − | `EXCEPT` | Q20 |
| Cartesian product | × | `CROSS JOIN` | not used |
| Grouping / aggregation | γ | `GROUP BY` + aggregates | Q11 |

## 10. Transactions and ACID

A **transaction** is a group of changes that must succeed together or not at all.

| Property | Meaning | In this project |
|---|---|---|
| **Atomicity** | All or nothing | Adding a student creates a user, a student row and a room link. If the room is full, everything is rolled back (`test_rooms.py`). Lab Part 6A shows step 1 being undone when step 2 fails |
| **Consistency** | The database moves from one valid state to another | CHECK, FK and triggers. Lab Part 6C runs `integrity_check`, `foreign_key_check` and a capacity query |
| **Isolation** | Transactions do not see each other's unfinished work | Lab Part 6I: connection B still sees the old value until A commits |
| **Durability** | Committed data survives | Lab Part 6D: close and re-open the database, the data is still there |

**Concurrency control**

- **SQLite** locks the whole database for writing, so only one writer at a time. Lab Part 6 shows the second writer getting `database is locked`.
- **PostgreSQL** locks single rows (MVCC). `assign_room` uses `SELECT ... FOR UPDATE` so two admins cannot take the last bed together. SQLite ignores that keyword. This was not tested on PostgreSQL here.
- **Deadlock:** two transactions each wait for a lock the other one holds. Not demonstrated here.

**Isolation levels (theory):**

| Level | Dirty read | Non-repeatable read | Phantom read |
|---|---|---|---|
| READ UNCOMMITTED | possible | possible | possible |
| READ COMMITTED (PostgreSQL default) | no | possible | possible |
| REPEATABLE READ | no | no | possible (not in PostgreSQL) |
| SERIALIZABLE (SQLite behaviour) | no | no | no |

**Recovery and backup:** SQLite writes a journal before changing the file, so a crash in the middle of a commit is undone when the database is opened again.
`scripts/backup_db.py` makes a consistent copy with SQLite's backup feature and can restore it. For PostgreSQL use `pg_dump`.

## 11. Indexing

An **index** is a separate sorted structure (a B-tree in SQLite) that lets the database jump to rows instead of reading the whole table.
Primary keys and UNIQUE columns get an index automatically.

| Index | Columns | Why |
|---|---|---|
| `ix_users_email` (unique) | `email` | login looks up by email |
| `ix_complaints_student_id` | `student_id` | "my complaints" |
| **`ix_complaints_status_created`** (composite) | `status, created_at` | filter by status and sort by date |
| `ix_students_room_id` | `room_id` | "who lives in this room?" and the capacity check |
| `ix_sessions_user_id` | `user_id` | find / delete a user's sessions |
| `ix_notices_pinned_created` | `pinned, created_at` | pinned first, newest first |

**Leftmost-prefix rule:** the composite index `(status, created_at)` helps `WHERE status = ?` and `WHERE status = ? ORDER BY created_at`, but not `WHERE created_at = ?` alone.

**Trade-off:** indexes speed up reads, but every INSERT / UPDATE / DELETE must also update them, and they use space.

**See it:** lab Part 7 prints `SEARCH ... USING INDEX` with the index and `SCAN` after it is dropped. With only 5 demo complaints the speed difference is invisible; the plan is what matters.

## 12. How the application talks to the database

- **Engine and session** (`database.py`): the engine is the connection to the database; a session is a unit of work (one per request, via `get_db`).
- **ORM vs raw SQL:** the ORM is used for normal work. Raw SQL is used only in `reports.py`, with fixed text (no user input), so there is nothing to inject. There is **no** "type your own SQL" box on purpose.
- **Migrations:** not used. Tables are created with `create_all`. If you change a table after real data exists, you need Alembic or an `ALTER TABLE`. This is the biggest next step for a real deployment.
- **Old database after this upgrade:** an old `hostelhub.db` still has the old text column and no new constraints. The app prints a warning. Run `python scripts/seed_demo_data.py --reset` once.

## 13. What is NOT covered (be ready to say so)

Stored procedures and functions (SQLite has none), `GRANT` / `REVOKE` and database users, PostgreSQL trigger code, partitioning, replication and sharding,
materialized views, query optimizer internals, B+ tree internals (explained only as an idea), deadlock and higher isolation level demonstrations, NoSQL databases, and migrations.

## 14. Commands to show it in a viva

```bash
python scripts/dbms_lab.py            # 8-part guided demo with real output (also saved in docs/DBMS_LAB_OUTPUT.md)
python -m pytest tests/test_dbms.py   # DBMS tests (raw SQL against the database)
python scripts/backup_db.py           # make a backup
```
Then open **Admin → DB Reports** in the browser to show SQL results in the application.

## 15. DBMS viva questions with answers

**1. What is a DBMS? Why not store data in files?**
Software that stores, protects and queries data. Files have no keys, constraints, transactions, concurrent access control or a query language, so each program must handle those itself.

**2. What is the difference between a primary key and a unique key?**
Both are unique. A table has one primary key and it can never be NULL. A table can have many UNIQUE columns (here: `email`, `student_code`, room `code`).

**3. What is a foreign key? Show one.**
A column that must match a primary key in another table. `complaints.student_id → students.id`, so a complaint cannot exist for a student that does not exist.

**4. What are `ON DELETE CASCADE` and `SET NULL`?**
They say what happens to child rows when the parent is deleted. Deleting a user cascades to their student row and complaints. Deleting a user only sets `user_id` to NULL in the security log, so the log stays.

**5. What is a composite key? Where is it used?**
A key made of several columns. `room_facilities(room_id, facility_id)`: the same facility cannot be linked twice to the same room.

**6. How is a many-to-many relationship stored?**
With a junction table that holds two foreign keys. Rooms and facilities are many-to-many, so `room_facilities` links them.

**7. What is normalization? Which normal form is your project in?**
Arranging data so each fact is stored once. Every table is in BCNF except `audit_logs`, which keeps a copy of the admin name on purpose, so that the history stays correct.

**8. Give an example of an anomaly your old design had.**
The old complaint stored the student's room. If the student moved, old complaints showed the wrong room (update anomaly). Now a complaint stores only `student_id` and the room is found with a JOIN.

**9. Which normal form did `rooms.facilities = "AC,WiFi"` break, and how did you fix it?**
1NF (values must be atomic). I created `facilities` and `room_facilities` tables.

**10. What is a CHECK constraint? Why add it when Pydantic already validates?**
A rule the database enforces for every row. Pydantic only protects the API. A script, a bug or direct SQL would bypass it, but not the CHECK.

**11. What is a view? What is the difference from a table?**
A saved query. It stores no data and always shows current data. `v_room_occupancy` joins rooms and students and counts occupancy.

**12. What is a trigger? Why did you need one?**
Code run automatically on INSERT / UPDATE / DELETE. "A room cannot have more students than its capacity" needs to count other rows, which a CHECK cannot do.

**13. Difference between WHERE and HAVING?**
WHERE filters rows before grouping. HAVING filters groups after GROUP BY (e.g. years with at least 2 students).

**14. INNER JOIN vs LEFT JOIN?**
INNER keeps only matching rows. LEFT keeps every row of the left table. In `v_room_occupancy` a LEFT JOIN makes empty rooms show with 0 students.

**15. What is a subquery? What is a correlated subquery?**
A query inside another. A correlated one uses a column of the outer query and is re-evaluated per row (Q16: count the students of *each* room).

**16. IN vs EXISTS?**
Both test membership. `EXISTS` stops at the first match. `NOT EXISTS` is a safe way to find rows without a partner (students without a room).

**17. What is ACID? Show each letter.**
Atomicity (rollback undoes step 1 when step 2 fails), Consistency (rules always hold), Isolation (B does not see A's uncommitted change), Durability (data is still there after re-opening). All four are in lab Part 6.

**18. What are the isolation levels and the anomalies they prevent?**
READ UNCOMMITTED, READ COMMITTED, REPEATABLE READ, SERIALIZABLE. They prevent dirty reads, non-repeatable reads and phantom reads step by step. SQLite behaves as serializable, and PostgreSQL's default is READ COMMITTED.

**19. What is a lock? What is a deadlock?**
A lock stops two transactions changing the same data together (SQLite locks the whole database for a writer). A deadlock is when each transaction waits for a lock held by the other.

**20. What is an index? What is its cost?**
A sorted structure (B-tree) that makes lookups fast. The cost is extra space and slower writes. I showed `SEARCH ... USING INDEX` versus `SCAN` using `EXPLAIN QUERY PLAN`.

**21. What is the leftmost-prefix rule?**
A composite index `(status, created_at)` can be used when the query filters on `status` (the first column), but not for `created_at` alone.

**22. What is a surrogate key? Why use it?**
A meaningless id used as the primary key. Natural values like email or room code can change, and every foreign key would have to change with them.

**23. How do you protect against SQL injection?**
Values are always sent as parameters by the ORM. The raw SQL reports are fixed text with no user input. A test proves the report endpoint ignores `'; DROP TABLE users; --`.

**24. How would you back up and recover the database?**
For SQLite: `scripts/backup_db.py` uses SQLite's backup feature and can restore it. For PostgreSQL: `pg_dump` and `pg_restore`. Lab Part 8 deletes all complaints and recovers them.

**25. What are the limits of your DBMS work?**
No stored procedures, no GRANT/REVOKE roles, no migrations (Alembic), triggers only for SQLite, PostgreSQL and concurrency on PostgreSQL not tested, and no deadlock demo.
