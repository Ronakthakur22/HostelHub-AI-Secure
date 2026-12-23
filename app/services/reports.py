# ================================================
# reports.py - SQL reports for the admin "DB Reports" page
#
# These use RAW SQL on purpose, so you can see SQL fundamentals inside the project:
#   VIEW, JOIN, LEFT JOIN, GROUP BY, HAVING, subquery (IN / NOT EXISTS), CASE.
#
# SECURITY: every query is fixed text written by us. No user input is ever added
# to the SQL, so SQL injection is impossible here. (There is no "type your own SQL" box.)
# ================================================

from sqlalchemy import text

REPORTS = [
    {
        "key": "room_occupancy",
        "title": "Room occupancy",
        "concept": "VIEW",
        "explain": "Reads the saved view v_room_occupancy (a LEFT JOIN of rooms and students with COUNT and GROUP BY). "
                   "Rooms with zero students still appear because of the LEFT JOIN.",
        "sql": """SELECT code, block, capacity, occupied, free_beds
FROM v_room_occupancy
ORDER BY code""",
    },
    {
        "key": "complaint_summary",
        "title": "Complaints per category and status",
        "concept": "VIEW + CASE (conditional aggregation)",
        "explain": "Reads the view v_complaint_summary. Inside the view, SUM(CASE WHEN ...) turns the status rows into columns (a pivot).",
        "sql": """SELECT category, total, pending, in_progress, resolved
FROM v_complaint_summary
ORDER BY total DESC, category""",
    },
    {
        "key": "block_summary",
        "title": "Beds per block",
        "concept": "GROUP BY + HAVING + aggregates",
        "explain": "Groups the rooms of the view by block. SUM adds numbers, COUNT counts rooms. HAVING filters AFTER grouping (WHERE filters before).",
        "sql": """SELECT block,
       COUNT(*)        AS rooms,
       SUM(capacity)   AS beds,
       SUM(occupied)   AS occupied,
       SUM(free_beds)  AS free_beds
FROM v_room_occupancy
GROUP BY block
HAVING SUM(capacity) > 0
ORDER BY block""",
    },
    {
        "key": "unresolved_students",
        "title": "Students with unresolved complaints",
        "concept": "JOIN + subquery (IN)",
        "explain": "Joins students, users and rooms. The inner SELECT (subquery) finds student ids whose complaint is not Resolved.",
        "sql": """SELECT st.student_code, u.full_name, r.code AS room
FROM students st
JOIN users u ON u.id = st.user_id
LEFT JOIN rooms r ON r.id = st.room_id
WHERE st.id IN (SELECT c.student_id
                FROM complaints c
                WHERE c.status <> 'Resolved')
ORDER BY st.student_code""",
    },
    {
        "key": "students_without_room",
        "title": "Students without a room",
        "concept": "NOT EXISTS (anti-join)",
        "explain": "NOT EXISTS keeps a student only when no matching room row exists. A student with room_id NULL matches nothing, so they are listed.",
        "sql": """SELECT st.student_code, u.full_name, st.course
FROM students st
JOIN users u ON u.id = st.user_id
WHERE NOT EXISTS (SELECT 1 FROM rooms r WHERE r.id = st.room_id)
ORDER BY st.student_code""",
    },
    {
        "key": "complaints_per_course",
        "title": "Complaints per course",
        "concept": "LEFT JOIN + GROUP BY + COUNT",
        "explain": "LEFT JOIN keeps courses even when no complaint exists (COUNT of a missing row is 0).",
        "sql": """SELECT st.course, COUNT(c.id) AS complaints
FROM students st
LEFT JOIN complaints c ON c.student_id = st.id
GROUP BY st.course
ORDER BY complaints DESC, st.course""",
    },
]


def run_reports(db):
    results = []
    for report in REPORTS:
        result = db.execute(text(report["sql"]))
        columns = list(result.keys())
        rows = [list(row) for row in result.fetchall()]
        results.append({
            "key": report["key"], "title": report["title"], "concept": report["concept"],
            "explain": report["explain"], "sql": report["sql"],
            "columns": columns, "rows": rows,
        })
    return results
