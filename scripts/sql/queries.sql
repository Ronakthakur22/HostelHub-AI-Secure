-- ============================================================================
-- HostelHub SQL practice queries (all are SELECT only, safe to run)
-- Tested on SQLite with the demo data from scripts/seed_demo_data.py
-- Run them with:  python scripts/dbms_lab.py --queries
-- Each query starts with a line like "-- Q1 | topic" and ends with a semicolon.
-- ============================================================================

-- Q1 | Selection (relational algebra: sigma). Rows that match a condition
SELECT * FROM students WHERE year = '2nd Year';

-- Q2 | Projection (pi). Only some columns, no repeated values
SELECT DISTINCT year FROM students ORDER BY year;

-- Q3 | ORDER BY and LIMIT. The 3 newest complaints
SELECT id, category, priority, status, created_at
FROM complaints
ORDER BY created_at DESC
LIMIT 3;

-- Q4 | WHERE with BETWEEN, IN and LIKE
SELECT code, capacity FROM rooms WHERE capacity BETWEEN 2 AND 3 AND block IN ('A', 'B');

-- Q5 | LIKE (pattern search). Names that contain the letter "a" in any case
SELECT full_name, email FROM users WHERE full_name LIKE '%a%' ORDER BY full_name;

-- Q6 | INNER JOIN. Student + login account + room
SELECT st.student_code, u.full_name, u.email, r.code AS room
FROM students st
JOIN users u ON u.id = st.user_id
JOIN rooms r ON r.id = st.room_id
ORDER BY st.student_code;

-- Q7 | LEFT JOIN. Every room, even empty ones
SELECT r.code, r.capacity, u.full_name AS student
FROM rooms r
LEFT JOIN students st ON st.room_id = r.id
LEFT JOIN users u ON u.id = st.user_id
ORDER BY r.code;

-- Q8 | Anti-join with LEFT JOIN ... IS NULL. Students without a room
SELECT st.student_code, u.full_name
FROM students st
JOIN users u ON u.id = st.user_id
LEFT JOIN rooms r ON r.id = st.room_id
WHERE r.id IS NULL;

-- Q9 | Join of four tables. Who raised which complaint, and where do they live?
SELECT c.id AS complaint, c.category, c.status, u.full_name, r.code AS room
FROM complaints c
JOIN students st ON st.id = c.student_id
JOIN users u ON u.id = st.user_id
LEFT JOIN rooms r ON r.id = st.room_id
ORDER BY c.id;

-- Q10 | Aggregate functions: COUNT, SUM, AVG, MIN, MAX
SELECT COUNT(*) AS rooms, SUM(capacity) AS total_beds, AVG(capacity) AS average_capacity,
       MIN(capacity) AS smallest, MAX(capacity) AS biggest
FROM rooms;

-- Q11 | GROUP BY. Number of rooms and beds in each block
SELECT block, COUNT(*) AS rooms, SUM(capacity) AS beds
FROM rooms
GROUP BY block
ORDER BY block;

-- Q12 | GROUP BY + HAVING. Years that have at least 2 students
SELECT year, COUNT(*) AS students
FROM students
GROUP BY year
HAVING COUNT(*) >= 2
ORDER BY year;

-- Q13 | COUNT(DISTINCT ...). In how many different rooms do students live?
SELECT COUNT(DISTINCT room_id) AS rooms_in_use FROM students;

-- Q14 | Subquery with IN. Students who have an unresolved complaint
SELECT student_code FROM students
WHERE id IN (SELECT student_id FROM complaints WHERE status <> 'Resolved');

-- Q15 | Scalar subquery. Rooms bigger than the average room
SELECT code, capacity FROM rooms
WHERE capacity > (SELECT AVG(capacity) FROM rooms);

-- Q16 | Correlated subquery. Rooms that still have a free bed
SELECT r.code, r.capacity,
       (SELECT COUNT(*) FROM students s WHERE s.room_id = r.id) AS occupied
FROM rooms r
WHERE (SELECT COUNT(*) FROM students s WHERE s.room_id = r.id) < r.capacity
ORDER BY r.code;

-- Q17 | NOT EXISTS. Rooms that nobody lives in
SELECT code FROM rooms r
WHERE NOT EXISTS (SELECT 1 FROM students s WHERE s.room_id = r.id);

-- Q18 | UNION. Students with a High priority complaint OR a Pending complaint
SELECT student_id FROM complaints WHERE priority = 'High'
UNION
SELECT student_id FROM complaints WHERE status = 'Pending';

-- Q19 | INTERSECT. High priority AND Pending
SELECT student_id FROM complaints WHERE priority = 'High'
INTERSECT
SELECT student_id FROM complaints WHERE status = 'Pending';

-- Q20 | EXCEPT (set difference). High priority but NOT Pending
SELECT student_id FROM complaints WHERE priority = 'High'
EXCEPT
SELECT student_id FROM complaints WHERE status = 'Pending';

-- Q21 | CASE expression. A label for every room
SELECT code,
       CASE
           WHEN (SELECT COUNT(*) FROM students s WHERE s.room_id = r.id) = 0 THEN 'Empty'
           WHEN (SELECT COUNT(*) FROM students s WHERE s.room_id = r.id) >= r.capacity THEN 'Full'
           ELSE 'Has free beds'
       END AS status
FROM rooms r
ORDER BY code;

-- Q22 | Conditional aggregation (pivot). Complaints per category split by status
SELECT category,
       SUM(CASE WHEN status = 'Pending' THEN 1 ELSE 0 END)     AS pending,
       SUM(CASE WHEN status = 'In Progress' THEN 1 ELSE 0 END) AS in_progress,
       SUM(CASE WHEN status = 'Resolved' THEN 1 ELSE 0 END)   AS resolved
FROM complaints
GROUP BY category;

-- Q23 | Many-to-many join through the junction table (rooms <-> facilities)
SELECT r.code, f.name AS facility
FROM rooms r
JOIN room_facilities rf ON rf.room_id = r.id
JOIN facilities f ON f.id = rf.facility_id
ORDER BY r.code, rf.position;

-- Q24 | GROUP BY on the junction table. How many rooms have each facility?
SELECT f.name, COUNT(*) AS rooms
FROM facilities f
JOIN room_facilities rf ON rf.facility_id = f.id
GROUP BY f.name
ORDER BY rooms DESC, f.name;

-- Q25 | Window function (needs SQLite 3.25 or newer). Rank rooms inside each block
SELECT block, code, capacity,
       RANK() OVER (PARTITION BY block ORDER BY capacity DESC) AS rank_in_block
FROM rooms
ORDER BY block, rank_in_block, code;

-- Q26 | Query a VIEW exactly like a table
SELECT * FROM v_room_occupancy WHERE free_beds > 0 ORDER BY free_beds DESC, code;
