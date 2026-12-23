# DBMS lab output

_Real output of `python scripts/dbms_lab.py`. Nothing is edited by hand._

```text
HostelHub DBMS lab
Run on 23 December 2026, 06:06 | SQLite 3.45.1
Database: temporary copy with the demo data (your real database is not used)

==============================================================================
PART 1. The schema: tables, views, indexes, triggers
==============================================================================
Everything the database contains (from the sqlite_master catalog):
  type    | name                                   | on_table           
  --------+----------------------------------------+--------------------
  index   | ix_audit_logs_created_at               | audit_logs         
  index   | ix_complaints_status_created           | complaints         
  index   | ix_complaints_student_id               | complaints         
  index   | ix_notices_pinned_created              | notices            
  index   | ix_security_events_created_at          | security_events    
  index   | ix_security_events_event_type          | security_events    
  index   | ix_sessions_token_hash                 | sessions           
  index   | ix_sessions_user_id                    | sessions           
  index   | ix_students_room_id                    | students           
  index   | ix_users_email                         | users              
  table   | audit_logs                             | audit_logs         
  table   | complaints                             | complaints         
  table   | facilities                             | facilities         
  table   | knowledge_docs                         | knowledge_docs     
  table   | mess_menu                              | mess_menu          
  table   | notices                                | notices            
  table   | room_facilities                        | room_facilities    
  table   | rooms                                  | rooms              
  table   | security_events                        | security_events    
  table   | sessions                               | sessions           
  table   | students                               | students           
  table   | users                                  | users              
  trigger | trg_rooms_capacity_not_below_occupancy | rooms              
  trigger | trg_rooms_no_delete_when_occupied      | rooms              
  trigger | trg_students_room_full_insert          | students           
  trigger | trg_students_room_full_update          | students           
  view    | v_complaint_summary                    | v_complaint_summary
  view    | v_room_occupancy                       | v_room_occupancy   
  (28 rows)

DDL (Data Definition Language): the CREATE TABLE statements really stored in the database

-- rooms
CREATE TABLE rooms (
	id INTEGER NOT NULL, 
	code VARCHAR(10) NOT NULL, 
	block VARCHAR(5) NOT NULL, 
	floor VARCHAR(20) NOT NULL, 
	capacity INTEGER NOT NULL, 
	PRIMARY KEY (id), 
	CONSTRAINT ck_rooms_capacity CHECK (capacity BETWEEN 1 AND 6), 
	UNIQUE (code)
)

-- room_facilities
CREATE TABLE room_facilities (
	room_id INTEGER NOT NULL, 
	facility_id INTEGER NOT NULL, 
	position INTEGER NOT NULL, 
	PRIMARY KEY (room_id, facility_id), 
	FOREIGN KEY(room_id) REFERENCES rooms (id) ON DELETE CASCADE, 
	FOREIGN KEY(facility_id) REFERENCES facilities (id) ON DELETE CASCADE
)

-- complaints
CREATE TABLE complaints (
	id INTEGER NOT NULL, 
	student_id INTEGER NOT NULL, 
	category VARCHAR(30) NOT NULL, 
	priority VARCHAR(10) NOT NULL, 
	status VARCHAR(20) NOT NULL, 
	description TEXT NOT NULL, 
	admin_response TEXT, 
	created_at DATETIME, 
	updated_at DATETIME, 
	resolved_at DATETIME, 
	PRIMARY KEY (id), 
	CONSTRAINT ck_complaints_priority CHECK (priority IN ('Low', 'Medium', 'High')), 
	CONSTRAINT ck_complaints_status CHECK (status IN ('Pending', 'In Progress', 'Resolved')), 
	CONSTRAINT ck_complaints_resolved_date CHECK (resolved_at IS NULL OR status = 'Resolved'), 
	FOREIGN KEY(student_id) REFERENCES students (id) ON DELETE CASCADE
)

Columns of the students table (pk = part of the PRIMARY KEY, notnull = NOT NULL):
  name         | type        | notnull | pk
  -------------+-------------+---------+---
  id           | INTEGER     | 1       | 1 
  user_id      | INTEGER     | 1       | 0 
  student_code | VARCHAR(10) | 1       | 0 
  course       | VARCHAR(60) | 1       | 0 
  year         | VARCHAR(20) | 1       | 0 
  contact      | VARCHAR(15) | 0       | 0 
  join_date    | DATETIME    | 0       | 0 
  room_id      | INTEGER     | 0       | 0 
  (8 rows)

Foreign keys of the students table (what each column points to, and the ON DELETE action):
  column_name | references_table | references_column | on_delete
  ------------+------------------+-------------------+----------
  room_id     | rooms            | id                | SET NULL 
  user_id     | users            | id                | CASCADE  
  (2 rows)

Foreign keys of room_facilities (a junction table with a COMPOSITE primary key):
  column_name | references_table | on_delete
  ------------+------------------+----------
  facility_id | facilities       | CASCADE  
  room_id     | rooms            | CASCADE  
  (2 rows)

==============================================================================
PART 2. SQL queries (scripts/sql/queries.sql)
==============================================================================

Q1 | Selection (relational algebra: sigma). Rows that match a condition
  SELECT * FROM students WHERE year = '2nd Year';
  id | user_id | student_code | course     | year     | contact    | join_date                  | room_id
  ---+---------+--------------+------------+----------+------------+----------------------------+--------
  1  | 2       | S001         | B.Tech CSE | 2nd Year | 9876543210 | 2024-07-15 00:00:00.000000 | 1      
  4  | 5       | S004         | BCA        | 2nd Year | 9876543213 | 2024-07-18 00:00:00.000000 | 7      
  (2 rows)

Q2 | Projection (pi). Only some columns, no repeated values
  SELECT DISTINCT year FROM students ORDER BY year;
  year    
  --------
  1st Year
  2nd Year
  3rd Year
  4th Year
  (4 rows)

Q3 | ORDER BY and LIMIT. The 3 newest complaints
  SELECT id, category, priority, status, created_at
  FROM complaints
  ORDER BY created_at DESC
  LIMIT 3;
  id | category   | priority | status      | created_at                
  ---+------------+----------+-------------+---------------------------
  4  | WiFi       | Medium   | Pending     | 2025-07-19 00:00:00.000000
  1  | Electrical | High     | Pending     | 2025-07-18 00:00:00.000000
  2  | Plumbing   | High     | In Progress | 2025-07-17 00:00:00.000000
  (3 rows)

Q4 | WHERE with BETWEEN, IN and LIKE
  SELECT code, capacity FROM rooms WHERE capacity BETWEEN 2 AND 3 AND block IN ('A', 'B');
  code  | capacity
  ------+---------
  A-101 | 2       
  A-102 | 2       
  A-103 | 3       
  B-202 | 2       
  B-204 | 2       
  (5 rows)

Q5 | LIKE (pattern search). Names that contain the letter "a" in any case
  SELECT full_name, email FROM users WHERE full_name LIKE '%a%' ORDER BY full_name;
  full_name    | email           
  -------------+-----------------
  Admin        | admin@demo.com  
  Ananya Iyer  | ananya@demo.com 
  Arjun Mehta  | arjun@demo.com  
  Karan Singh  | karan@demo.com  
  Priya Patel  | priya@demo.com  
  Rahul Sharma | student@demo.com
  Sneha Reddy  | sneha@demo.com  
  (7 rows)

Q6 | INNER JOIN. Student + login account + room
  SELECT st.student_code, u.full_name, u.email, r.code AS room
  FROM students st
  JOIN users u ON u.id = st.user_id
  JOIN rooms r ON r.id = st.room_id
  ORDER BY st.student_code;
  student_code | full_name    | email            | room 
  -------------+--------------+------------------+------
  S001         | Rahul Sharma | student@demo.com | A-101
  S002         | Priya Patel  | priya@demo.com   | B-204
  S003         | Arjun Mehta  | arjun@demo.com   | A-103
  S004         | Sneha Reddy  | sneha@demo.com   | C-301
  S005         | Karan Singh  | karan@demo.com   | B-202
  (5 rows)

Q7 | LEFT JOIN. Every room, even empty ones
  SELECT r.code, r.capacity, u.full_name AS student
  FROM rooms r
  LEFT JOIN students st ON st.room_id = r.id
  LEFT JOIN users u ON u.id = st.user_id
  ORDER BY r.code;
  code  | capacity | student     
  ------+----------+-------------
  A-101 | 2        | Rahul Sharma
  A-102 | 2        | NULL        
  A-103 | 3        | Arjun Mehta 
  B-201 | 1        | NULL        
  B-202 | 2        | Karan Singh 
  B-204 | 2        | Priya Patel 
  C-301 | 2        | Sneha Reddy 
  C-302 | 3        | NULL        
  (8 rows)

Q8 | Anti-join with LEFT JOIN ... IS NULL. Students without a room
  SELECT st.student_code, u.full_name
  FROM students st
  JOIN users u ON u.id = st.user_id
  LEFT JOIN rooms r ON r.id = st.room_id
  WHERE r.id IS NULL;
  student_code | full_name  
  -------------+------------
  S006         | Ananya Iyer
  (1 row)

Q9 | Join of four tables. Who raised which complaint, and where do they live?
  SELECT c.id AS complaint, c.category, c.status, u.full_name, r.code AS room
  FROM complaints c
  JOIN students st ON st.id = c.student_id
  JOIN users u ON u.id = st.user_id
  LEFT JOIN rooms r ON r.id = st.room_id
  ORDER BY c.id;
  complaint | category   | status      | full_name    | room 
  ----------+------------+-------------+--------------+------
  1         | Electrical | Pending     | Rahul Sharma | A-101
  2         | Plumbing   | In Progress | Priya Patel  | B-204
  3         | Cleaning   | Resolved    | Arjun Mehta  | A-103
  4         | WiFi       | Pending     | Sneha Reddy  | C-301
  5         | Furniture  | In Progress | Karan Singh  | B-202
  (5 rows)

Q10 | Aggregate functions: COUNT, SUM, AVG, MIN, MAX
  SELECT COUNT(*) AS rooms, SUM(capacity) AS total_beds, AVG(capacity) AS average_capacity,
         MIN(capacity) AS smallest, MAX(capacity) AS biggest
  FROM rooms;
  rooms | total_beds | average_capacity | smallest | biggest
  ------+------------+------------------+----------+--------
  8     | 17         | 2.125            | 1        | 3      
  (1 row)

Q11 | GROUP BY. Number of rooms and beds in each block
  SELECT block, COUNT(*) AS rooms, SUM(capacity) AS beds
  FROM rooms
  GROUP BY block
  ORDER BY block;
  block | rooms | beds
  ------+-------+-----
  A     | 3     | 7   
  B     | 3     | 5   
  C     | 2     | 5   
  (3 rows)

Q12 | GROUP BY + HAVING. Years that have at least 2 students
  SELECT year, COUNT(*) AS students
  FROM students
  GROUP BY year
  HAVING COUNT(*) >= 2
  ORDER BY year;
  year     | students
  ---------+---------
  1st Year | 2       
  2nd Year | 2       
  (2 rows)

Q13 | COUNT(DISTINCT ...). In how many different rooms do students live?
  SELECT COUNT(DISTINCT room_id) AS rooms_in_use FROM students;
  rooms_in_use
  ------------
  5           
  (1 row)

Q14 | Subquery with IN. Students who have an unresolved complaint
  SELECT student_code FROM students
  WHERE id IN (SELECT student_id FROM complaints WHERE status <> 'Resolved');
  student_code
  ------------
  S001        
  S002        
  S004        
  S005        
  (4 rows)

Q15 | Scalar subquery. Rooms bigger than the average room
  SELECT code, capacity FROM rooms
  WHERE capacity > (SELECT AVG(capacity) FROM rooms);
  code  | capacity
  ------+---------
  A-103 | 3       
  C-302 | 3       
  (2 rows)

Q16 | Correlated subquery. Rooms that still have a free bed
  SELECT r.code, r.capacity,
         (SELECT COUNT(*) FROM students s WHERE s.room_id = r.id) AS occupied
  FROM rooms r
  WHERE (SELECT COUNT(*) FROM students s WHERE s.room_id = r.id) < r.capacity
  ORDER BY r.code;
  code  | capacity | occupied
  ------+----------+---------
  A-101 | 2        | 1       
  A-102 | 2        | 0       
  A-103 | 3        | 1       
  B-201 | 1        | 0       
  B-202 | 2        | 1       
  B-204 | 2        | 1       
  C-301 | 2        | 1       
  C-302 | 3        | 0       
  (8 rows)

Q17 | NOT EXISTS. Rooms that nobody lives in
  SELECT code FROM rooms r
  WHERE NOT EXISTS (SELECT 1 FROM students s WHERE s.room_id = r.id);
  code 
  -----
  A-102
  B-201
  C-302
  (3 rows)

Q18 | UNION. Students with a High priority complaint OR a Pending complaint
  SELECT student_id FROM complaints WHERE priority = 'High'
  UNION
  SELECT student_id FROM complaints WHERE status = 'Pending';
  student_id
  ----------
  1         
  2         
  4         
  (3 rows)

Q19 | INTERSECT. High priority AND Pending
  SELECT student_id FROM complaints WHERE priority = 'High'
  INTERSECT
  SELECT student_id FROM complaints WHERE status = 'Pending';
  student_id
  ----------
  1         
  (1 row)

Q20 | EXCEPT (set difference). High priority but NOT Pending
  SELECT student_id FROM complaints WHERE priority = 'High'
  EXCEPT
  SELECT student_id FROM complaints WHERE status = 'Pending';
  student_id
  ----------
  2         
  (1 row)

Q21 | CASE expression. A label for every room
  SELECT code,
         CASE
             WHEN (SELECT COUNT(*) FROM students s WHERE s.room_id = r.id) = 0 THEN 'Empty'
             WHEN (SELECT COUNT(*) FROM students s WHERE s.room_id = r.id) >= r.capacity THEN 'Full'
             ELSE 'Has free beds'
         END AS status
  FROM rooms r
  ORDER BY code;
  code  | status       
  ------+--------------
  A-101 | Has free beds
  A-102 | Empty        
  A-103 | Has free beds
  B-201 | Empty        
  B-202 | Has free beds
  B-204 | Has free beds
  C-301 | Has free beds
  C-302 | Empty        
  (8 rows)

Q22 | Conditional aggregation (pivot). Complaints per category split by status
  SELECT category,
         SUM(CASE WHEN status = 'Pending' THEN 1 ELSE 0 END)     AS pending,
         SUM(CASE WHEN status = 'In Progress' THEN 1 ELSE 0 END) AS in_progress,
         SUM(CASE WHEN status = 'Resolved' THEN 1 ELSE 0 END)   AS resolved
  FROM complaints
  GROUP BY category;
  category   | pending | in_progress | resolved
  -----------+---------+-------------+---------
  Cleaning   | 0       | 0           | 1       
  Electrical | 1       | 0           | 0       
  Furniture  | 0       | 1           | 0       
  Plumbing   | 0       | 1           | 0       
  WiFi       | 1       | 0           | 0       
  (5 rows)

Q23 | Many-to-many join through the junction table (rooms <-> facilities)
  SELECT r.code, f.name AS facility
  FROM rooms r
  JOIN room_facilities rf ON rf.room_id = r.id
  JOIN facilities f ON f.id = rf.facility_id
  ORDER BY r.code, rf.position;
  code  | facility
  ------+---------
  A-101 | AC      
  A-101 | WiFi    
  A-102 | WiFi    
  A-103 | WiFi    
  B-201 | AC      
  B-201 | WiFi    
  B-201 | TV      
  B-202 | AC      
  (13 rows, 5 more not shown)

Q24 | GROUP BY on the junction table. How many rooms have each facility?
  SELECT f.name, COUNT(*) AS rooms
  FROM facilities f
  JOIN room_facilities rf ON rf.facility_id = f.id
  GROUP BY f.name
  ORDER BY rooms DESC, f.name;
  name | rooms
  -----+------
  WiFi | 8    
  AC   | 4    
  TV   | 1    
  (3 rows)

Q25 | Window function (needs SQLite 3.25 or newer). Rank rooms inside each block
  SELECT block, code, capacity,
         RANK() OVER (PARTITION BY block ORDER BY capacity DESC) AS rank_in_block
  FROM rooms
  ORDER BY block, rank_in_block, code;
  block | code  | capacity | rank_in_block
  ------+-------+----------+--------------
  A     | A-103 | 3        | 1            
  A     | A-101 | 2        | 2            
  A     | A-102 | 2        | 2            
  B     | B-202 | 2        | 1            
  B     | B-204 | 2        | 1            
  B     | B-201 | 1        | 3            
  C     | C-302 | 3        | 1            
  C     | C-301 | 2        | 2            
  (8 rows)

Q26 | Query a VIEW exactly like a table
  SELECT * FROM v_room_occupancy WHERE free_beds > 0 ORDER BY free_beds DESC, code;
  room_id | code  | block | floor     | capacity | occupied | free_beds
  --------+-------+-------+-----------+----------+----------+----------
  8       | C-302 | C     | 3rd Floor | 3        | 0        | 3        
  2       | A-102 | A     | 1st Floor | 2        | 0        | 2        
  3       | A-103 | A     | 1st Floor | 3        | 1        | 2        
  1       | A-101 | A     | 1st Floor | 2        | 1        | 1        
  4       | B-201 | B     | 2nd Floor | 1        | 0        | 1        
  5       | B-202 | B     | 2nd Floor | 2        | 1        | 1        
  6       | B-204 | B     | 2nd Floor | 2        | 1        | 1        
  7       | C-301 | C     | 3rd Floor | 2        | 1        | 1        
  (8 rows)

==============================================================================
PART 3. DML inside a transaction (TCL: BEGIN / ROLLBACK / COMMIT)
==============================================================================
rooms before:      8
inside the transaction (INSERT + UPDATE + DELETE done, not saved yet):
  rooms now:       8 | A-102 capacity = 3
after ROLLBACK:   8 | A-102 capacity = 2   (everything was undone)

==============================================================================
PART 4. Integrity constraints: the database refuses wrong data
==============================================================================
Each statement below is WRONG on purpose. The database itself says no (Python is not involved).

  [REFUSED ] CHECK        : room with capacity 0
             -> CHECK constraint failed: ck_rooms_capacity
  [REFUSED ] CHECK        : user with role 'superuser'
             -> CHECK constraint failed: ck_users_role
  [REFUSED ] CHECK        : complaint priority 'Urgent'
             -> CHECK constraint failed: ck_complaints_priority
  [REFUSED ] CHECK (2 cols): resolved_at filled but status is Pending
             -> CHECK constraint failed: ck_complaints_resolved_date
  [REFUSED ] CHECK        : contact number with 5 digits
             -> CHECK constraint failed: ck_students_contact
  [REFUSED ] UNIQUE       : second account with the same email
             -> UNIQUE constraint failed: users.email
  [REFUSED ] NOT NULL     : room without a code
             -> NOT NULL constraint failed: rooms.code
  [REFUSED ] FOREIGN KEY  : student that belongs to a user that does not exist
             -> FOREIGN KEY constraint failed
  [REFUSED ] FOREIGN KEY  : complaint of a student that does not exist
             -> FOREIGN KEY constraint failed
  [REFUSED ] PRIMARY KEY  : the same (room, facility) pair twice in the junction table
             -> UNIQUE constraint failed: room_facilities.room_id, room_facilities.facility_id

Triggers (rules that need more than a simple CHECK):
  [ALLOWED ] TRIGGER      : Ananya takes the only bed of B-201 (capacity 1). This is fine
  [REFUSED ] TRIGGER      : Karan also wants B-201, which is now full
             -> Room is full (database rule)
                 (back to normal: Ananya leaves B-201, then joins A-103 which has 3 beds)
  [REFUSED ] TRIGGER      : shrink A-103 to capacity 1 while 2 students live there
             -> Capacity is lower than the number of students (database rule)
  [REFUSED ] TRIGGER      : delete room A-101 that still has a student
             -> Room still has students (database rule)

Ananya is back to 'no room', so the demo data is the same as before:
  code  | capacity | occupied | free_beds
  ------+----------+----------+----------
  A-103 | 3        | 1        | 2        
  B-201 | 1        | 0        | 1        
  (2 rows)

==============================================================================
PART 5. Referential actions: ON DELETE CASCADE
==============================================================================
Deleting ONE user row. The database removes the student row and the complaints by itself.

before          users, students, complaints = [7, 6, 5]
after DELETE    users, students, complaints = [6, 5, 4]   (Rahul, his profile and his complaint are gone)
after ROLLBACK  users, students, complaints = [7, 6, 5]

==============================================================================
PART 6. Transactions and ACID
==============================================================================

A = ATOMICITY (all or nothing)
  step 1 ok:   A-101 capacity is now 3
  [REFUSED ] step 2:      capacity 99 breaks the CHECK constraint
             -> CHECK constraint failed: ck_rooms_capacity
  ROLLBACK:    A-101 capacity is back to 2  (step 1 was undone too)

C = CONSISTENCY (rules always hold)
  PRAGMA integrity_check      -> ok
  foreign key violations      -> 0
  rooms over capacity         -> 0

I = ISOLATION (one transaction does not see another one's unfinished work)
  connection A (not committed yet) sees capacity = 5
  connection B                     sees capacity = 2   <- old value
  after A does COMMIT, B sees      capacity = 5

LOCKING (two writers at the same time)
  [REFUSED ] connection B tries to write while A holds the lock
             -> database is locked

D = DURABILITY (committed data survives)
  after closing and re-opening the database: floor = 1st Floor (renovated)

==============================================================================
PART 7. Indexes: EXPLAIN QUERY PLAN
==============================================================================
An index is like the index at the end of a book. The database jumps to the right page
instead of reading every row (SCAN). SQLite prints which way it will use.

WITH the indexes:
  complaints by student_id           -> SEARCH complaints USING INDEX ix_complaints_student_id (student_id=?)
  complaints by status + date        -> SEARCH complaints USING INDEX ix_complaints_status_created (status=?)
  users by email (UNIQUE index)      -> SEARCH users USING INDEX ix_users_email (email=?)

After DROP INDEX:
  complaints by student_id           -> SCAN complaints
  complaints by status + date        -> SCAN complaints; USE TEMP B-TREE FOR ORDER BY

Indexes created again. Trade-off: indexes make reads faster but every INSERT/UPDATE must also update them.

==============================================================================
PART 8. Backup and recovery
==============================================================================
1. backup file created (sqlite backup API): dbms_lab_backup_tmp.db
2. disaster! all complaints deleted:  complaints = 0
3. restored from the backup:          complaints = 5

End of lab.
```
