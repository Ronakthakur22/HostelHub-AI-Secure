# Database design

SQLAlchemy creates the tables when the app starts (`create_all`). SQLite is the default. PostgreSQL works by changing `DATABASE_URL`.
Foreign keys are switched on for SQLite (`PRAGMA foreign_keys=ON`).

## ER diagram

```mermaid
erDiagram
    USERS ||--o| STUDENTS : "has one profile"
    USERS ||--o{ SESSIONS : "logs in with"
    ROOMS ||--o{ STUDENTS : "houses"
    ROOMS ||--o{ ROOM_FACILITIES : "has"
    FACILITIES ||--o{ ROOM_FACILITIES : "is in"
    STUDENTS ||--o{ COMPLAINTS : "raises"
    USERS |o--o{ SECURITY_EVENTS : "causes"
    USERS |o--o{ AUDIT_LOGS : "performs"

    USERS {
        int id PK
        string full_name
        string email UK
        string password_hash
        string role "student or admin"
        bool is_active
        datetime created_at
    }
    STUDENTS {
        int id PK
        int user_id FK
        string student_code UK "S001"
        string course
        string year
        string contact
        datetime join_date
        int room_id FK "can be empty"
    }
    ROOMS {
        int id PK
        string code UK "A-101"
        string block
        string floor
        int capacity "CHECK 1 to 6"
    }
    FACILITIES {
        int id PK
        string name UK "AC, WiFi, TV"
    }
    ROOM_FACILITIES {
        int room_id PK, FK
        int facility_id PK, FK
        int position
    }
    COMPLAINTS {
        int id PK
        int student_id FK
        string category
        string priority
        string status
        text description
        text admin_response
        datetime created_at
        datetime resolved_at
    }
    SESSIONS {
        int id PK
        string token_hash UK
        int user_id FK
        datetime expires_at
    }
    NOTICES {
        int id PK
        string title
        text body
        bool pinned
        string audience "everyone or admin"
        string posted_by
    }
    MESS_MENU {
        int id PK
        string day UK
        string breakfast
        string lunch
        string snacks
        string dinner
    }
    KNOWLEDGE_DOCS {
        int id PK
        string title
        text content
        string access_level "public or admin"
    }
    SECURITY_EVENTS {
        int id PK
        string event_type
        string severity
        int user_id FK
        string ip
        string detail
        int risk_score
        datetime created_at
    }
    AUDIT_LOGS {
        int id PK
        int user_id FK
        string actor_name
        string action
        string target
        datetime created_at
    }
```

`NOTICES`, `MESS_MENU` and `KNOWLEDGE_DOCS` have no relationships to other tables. `ROOM_FACILITIES` is the junction table of the many-to-many relation between rooms and facilities (composite primary key).

## Design decisions

- **Users and students are separate tables.** Admins also log in but have no student profile.
- **Room occupancy is not stored.** It is counted from `students.room_id`, so the number can never be out of sync. The capacity check runs in `services/room_service.py`.
- **Only the hash of the session token is stored**, never the token itself.
- **Deleting a user** deletes their student profile, complaints and sessions (cascade). Events and audit rows keep existing (`user_id` becomes empty).
- **Demo data is separate:** `scripts/seed_demo_data.py` is the only place that creates demo rows.
- **No Alembic yet.** If you change a table after real data exists, you will need a migration tool (Alembic) or a manual `ALTER TABLE`.

## Constraints, indexes, views and triggers

The full explanation (with normalization, ACID, SQL and viva questions) is in **`docs/DBMS_FUNDAMENTALS.md`**.

- **12 CHECK constraints** refuse invalid values inside the database (for example `rooms.capacity BETWEEN 1 AND 6`, `users.role IN ('student','admin')`, and `resolved_at IS NULL OR status = 'Resolved'`).
- **Indexes:** `ix_users_email` (unique), `ix_complaints_student_id`, `ix_complaints_status_created` (composite), `ix_students_room_id`, `ix_sessions_user_id`, `ix_notices_pinned_created`.
- **Views:** `v_room_occupancy`, `v_complaint_summary` (created at start-up by `app/db_extras.py`).
- **Triggers (SQLite):** room full on insert, room full on move, capacity below occupancy, delete of an occupied room.
- **Facilities** are normalized: the old text column `rooms.facilities` ("AC,WiFi") was replaced by `facilities` + `room_facilities`.
- **Upgrade note:** an old `hostelhub.db` must be reset once: `python scripts/seed_demo_data.py --reset`.
