# What changed from the old HostelHub (and why)

The old project is kept untouched in `legacy_frontend/`.

## Features that were kept (and moved)

| Old (HTML/JS) | New (Python) |
|---|---|
| Login page | `app/templates/login.html` + `POST /api/auth/login` |
| Student dashboard, today's mess, notices | `student/dashboard.html` (real data from the database) |
| Complaints with category, priority, status, filters | `student/complaints.html`, `admin/complaints.html` |
| Mess menu with day tabs | `student/mess.html` (tabs are links, so no JavaScript is needed) |
| Notices with pinning | `student/notices.html`, `admin/notices.html` |
| Admin: students, search, add, remove | `admin/students.html` (+ edit) |
| Admin: complaint status buttons | `admin/complaints.html` (same buttons + reply) |
| Admin: stats and category bar chart | `admin/dashboard.html` |
| `style.css` (colors, cards, badges, modal, toast) | kept, moved to `app/static/css/style.css`, responsive rules added at the end |
| `data.js` fake data | `scripts/seed_demo_data.py` (demo data is now separate from real data) |

## New features

Registration, change password, student profile + room page, rooms management with capacity rules, edit student, admin replies on complaints,
complaint search, mess menu editing, staff-only notices, the AI assistant, the security dashboard, audit log, rate limiting, tests, Docker.

## What was removed or changed, and the reason

| Old behaviour | Change | Why |
|---|---|---|
| Passwords written in `data.js` | Passwords are hashed with bcrypt in the database | Anyone could read the old passwords with View Source |
| Login saved in `localStorage` (role included) | Server-side session; the role is read from the database | A user could edit `localStorage` and become admin |
| "Student / Admin" toggle on the login page | Removed. One form; the server knows the role | The toggle was only a hint and suggested the browser decides the role |
| Every student could see every complaint | A student only gets their own complaints (checked in the query) | It was a privacy bug |
| `innerHTML` with user text | Jinja2 auto-escaping and `textContent` | Prevents XSS |
| Inline `onclick="..."` and inline `<script>` | `data-` attributes + separate `.js` files | The Content Security Policy blocks inline code, which gives a second layer against XSS |
| Fake numbers (120 students, 98%, 4.8★, fake activity list, "4 meals") | Real numbers from the database, or feature highlights on the login page | The spec says no fake dashboard numbers |
| Hardcoded room dropdown in the add-student form | Built from the rooms table (full rooms are disabled) | It was out of sync and missing 3 rooms |
| Student ids `"S00" + count` | Ids come from the database id (`S001`, `S002`, ...) | The old way could create duplicates after a removal |
| Students linked to logins by name text | Linked with a foreign key (`students.user_id`) | Names are not unique |
| Bootstrap (in the plan) | **Not used.** Kept the original CSS | Bootstrap and the old CSS both define `.btn`, `.card`, `.badge`, `.modal-*`, `.form-label`. Using both would break the design. The original design was also kept, and responsive rules were added |
| Alembic migrations (in the plan) | **Not used.** Tables are created with `create_all` + a seed script | Spec allows "a clear schema setup". Alembic can be added later when the tables change in production |

## DBMS upgrade (added later)

| Change | Why |
|---|---|
| `rooms.facilities` text column replaced by `facilities` + `room_facilities` tables | The text `"AC,WiFi"` broke First Normal Form. The pages and API behave the same |
| 12 CHECK constraints, 5 new explicit indexes | The database now refuses invalid data by itself |
| 2 views, 4 triggers (`app/db_extras.py`) | Reusable queries and database-level business rules |
| *DB Reports* admin page + `GET /api/admin/reports` | Shows SQL (JOIN, GROUP BY, HAVING, subqueries) working on real data |
| `scripts/sql/queries.sql`, `scripts/dbms_lab.py`, `scripts/backup_db.py` | SQL practice, a guided DBMS demo with real output, backup and restore |
| `docs/DBMS_FUNDAMENTALS.md`, `docs/DBMS_LAB_OUTPUT.md` | Explanations, normalization analysis, viva questions |
| Route handling of `IntegrityError` when the database refuses a change | A clear 409 message instead of a crash if a trigger fires |
| `tests/conftest.py` installs the views and triggers | So tests run on the same database objects as the real app |

Everything else (login, roles, assistant, security) is unchanged.
**Existing databases:** run `python scripts/seed_demo_data.py --reset` once (the app prints a warning if it detects an old database).
