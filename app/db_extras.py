# ================================================
# db_extras.py - database OBJECTS that live inside the database itself
#
#   VIEW    = a saved SELECT query that behaves like a table
#   TRIGGER = code the database runs automatically when rows change
#
# Why triggers when Python already checks the rules?
#   Python checks the rule first (nice error message). The trigger is a SAFETY NET:
#   even a bug, a second server or someone typing SQL directly cannot break the rule.
#   This idea is called "defense in depth".
#
# Views use standard SQL (SQLite and PostgreSQL).
# Triggers are written in SQLite syntax, so they are only installed on SQLite.
# (PostgreSQL needs a different trigger language. Not included here.)
# Everything is re-created every time the app starts, so it is safe to run again.
# ================================================

VIEWS = {
    # how many students live in each room, and how many beds are free
    "v_room_occupancy": """
        SELECT r.id AS room_id, r.code, r.block, r.floor, r.capacity,
               COUNT(s.id) AS occupied,
               r.capacity - COUNT(s.id) AS free_beds
        FROM rooms r
        LEFT JOIN students s ON s.room_id = r.id
        GROUP BY r.id, r.code, r.block, r.floor, r.capacity
    """,

    # complaints per category, split by status (conditional aggregation)
    "v_complaint_summary": """
        SELECT category,
               COUNT(*) AS total,
               SUM(CASE WHEN status = 'Pending' THEN 1 ELSE 0 END) AS pending,
               SUM(CASE WHEN status = 'In Progress' THEN 1 ELSE 0 END) AS in_progress,
               SUM(CASE WHEN status = 'Resolved' THEN 1 ELSE 0 END) AS resolved
        FROM complaints
        GROUP BY category
    """,
}

TRIGGERS = {
    # rule 1: a student cannot be INSERTED into a room that is already full
    "trg_students_room_full_insert": """
        CREATE TRIGGER trg_students_room_full_insert
        BEFORE INSERT ON students
        WHEN NEW.room_id IS NOT NULL
         AND (SELECT COUNT(*) FROM students WHERE room_id = NEW.room_id)
             >= (SELECT capacity FROM rooms WHERE id = NEW.room_id)
        BEGIN
            SELECT RAISE(ABORT, 'Room is full (database rule)');
        END
    """,

    # rule 2: a student cannot be MOVED into a room that is already full
    "trg_students_room_full_update": """
        CREATE TRIGGER trg_students_room_full_update
        BEFORE UPDATE OF room_id ON students
        WHEN NEW.room_id IS NOT NULL
         AND (SELECT COUNT(*) FROM students WHERE room_id = NEW.room_id AND id <> NEW.id)
             >= (SELECT capacity FROM rooms WHERE id = NEW.room_id)
        BEGIN
            SELECT RAISE(ABORT, 'Room is full (database rule)');
        END
    """,

    # rule 3: capacity cannot be made smaller than the number of students inside
    "trg_rooms_capacity_not_below_occupancy": """
        CREATE TRIGGER trg_rooms_capacity_not_below_occupancy
        BEFORE UPDATE OF capacity ON rooms
        WHEN NEW.capacity < (SELECT COUNT(*) FROM students WHERE room_id = OLD.id)
        BEGIN
            SELECT RAISE(ABORT, 'Capacity is lower than the number of students (database rule)');
        END
    """,

    # rule 4: a room that still has students cannot be deleted
    "trg_rooms_no_delete_when_occupied": """
        CREATE TRIGGER trg_rooms_no_delete_when_occupied
        BEFORE DELETE ON rooms
        WHEN (SELECT COUNT(*) FROM students WHERE room_id = OLD.id) > 0
        BEGIN
            SELECT RAISE(ABORT, 'Room still has students (database rule)');
        END
    """,
}


def install_db_objects(engine):
    # exec_driver_sql sends the text exactly as written (no ":name" parameter parsing)
    with engine.begin() as conn:
        for name, select_sql in VIEWS.items():
            conn.exec_driver_sql("DROP VIEW IF EXISTS " + name)
            conn.exec_driver_sql("CREATE VIEW " + name + " AS " + select_sql)

        if engine.dialect.name == "sqlite":
            for name, trigger_sql in TRIGGERS.items():
                conn.exec_driver_sql("DROP TRIGGER IF EXISTS " + name)
                conn.exec_driver_sql(trigger_sql)


def drop_db_objects(engine):
    # views must be dropped BEFORE their tables on PostgreSQL
    # (SQLite triggers disappear together with their tables)
    with engine.begin() as conn:
        for name in VIEWS:
            conn.exec_driver_sql("DROP VIEW IF EXISTS " + name)
