# Module notes (for viva and interviews)

For each module: the problem, why this technology, how it works, what happens when a user uses it, Python concepts, security concepts, limits, and a likely question.

---

## 1. Authentication and sessions (`security/passwords.py`, `sessions.py`, `routers/auth.py`)

- **Problem:** know who is using the app, without storing passwords in a readable way.
- **Why bcrypt + server-side sessions:** bcrypt is slow on purpose and adds a random salt. Server-side sessions can be deleted, so logout really logs out.
- **How it works:** login → check rate limit → find user by email → `bcrypt.checkpw` → create a random token → store its SHA-256 hash in `sessions` → send the token in an `HttpOnly` cookie. Each request: hash the cookie, look up the row, check expiry and `is_active`.
- **Python concepts:** functions, modules, `secrets.token_urlsafe`, `hashlib`, dictionaries, exceptions (`HTTPException`), `datetime` arithmetic.
- **Security concepts:** hashing vs encryption, salting, session fixation basics, cookie flags, timing attacks (dummy hash), user enumeration.
- **Limits:** no email verification, no password reset, no 2FA, sessions are not renewed.
- **Question:** *Why do you store the hash of the token and not the token?* → If the database leaks, the attacker still cannot use the sessions.

## 2. Authorization / roles (`security/dependencies.py`)

- **Problem:** a student must not do admin things or read other students' data.
- **Why FastAPI dependencies:** one small function (`require_admin`) is reused by every admin route, so nobody can forget the check.
- **How it works:** `require_admin` depends on `require_user`. The role is read from the `users` table. A student gets 403 and a `unauthorized_access` event is saved.
- **Python concepts:** functions as arguments (`Depends`), decorators, custom exceptions, inheritance of dependencies.
- **Security concepts:** authentication ≠ authorization, least privilege, never trust the frontend, IDOR (insecure direct object reference) protection in `get_complaint`.
- **Limits:** only two roles.
- **Question:** *What is IDOR and where is it prevented?* → Changing an id in the URL to read another user's data. `GET /api/complaints/{id}` checks that the complaint belongs to the logged-in student.

## 3. Student and admin modules (`routers/`, `services/`)

- **Problem:** the real hostel work: complaints, rooms, notices, mess, students.
- **Why services:** the capacity rule lives in one function (`assign_room`) used by add-student and edit-student.
- **How it works (rooms):** count students in the room → if `count >= capacity` raise `ValueError` → the route rolls back and answers 400. Occupancy is counted, not stored, so it can't go out of sync.
- **Python concepts:** classes (models), relationships, list comprehensions, `try/except`, properties (`@property occupied`).
- **Security concepts:** server-side validation of business rules, atomic transactions (change + audit row), row locking.
- **Limits:** SQLite can't lock rows; use PostgreSQL for real concurrency.
- **Question:** *Why not store `occupied` in the rooms table?* → Two numbers that must always agree will eventually disagree.

## 4. Input validation (`schemas/`)

- **Problem:** never trust data from the browser.
- **Why Pydantic:** declares the rules once; FastAPI rejects bad data automatically (422).
- **How it works:** `field_validator` functions clean (`clean_text`) and check each field. Extra fields like `role` are ignored.
- **Python concepts:** classes, inheritance (`StudentFields`), type hints, regular expressions.
- **Security concepts:** allow-lists (only known categories/years), mass assignment protection, length limits.
- **Limits:** free text (descriptions) can contain `<` characters. Safety comes from output escaping, not from deleting characters.

## 5. Rate limiting (`security/rate_limit.py`)

- **Problem:** password guessing, spam and AI cost abuse.
- **How it works:** a dictionary stores recent request times per key (IP, IP+email, user id). If there are `max` requests inside `window` seconds, answer 429 and log it.
- **Python concepts:** dictionaries, lists, `time.time()`, threading `Lock`.
- **Limits:** memory only, per process, resets on restart.
- **Question:** *How would you scale it?* → Move the counters to Redis.

## 6. Prompt injection detector (`security/prompt_injection.py`)

- **Problem:** users may try to trick the assistant ("ignore all previous instructions").
- **Why rules first:** easy to read, explain and test. No machine learning needed to start.
- **How it works:** clean the text → run regular expressions → add the score of every matching rule → level none / low / medium / high → log and/or block.
- **Python concepts:** `re` module, compiled patterns, lists of dictionaries, `unicodedata`, `str.translate`.
- **Security concepts:** direct vs indirect injection, defence in depth, false positives vs false negatives.
- **Limits:** misses paraphrases and other languages (see `AI_SECURITY_EVALUATION.md`).
- **Question:** *Is your detector enough?* → No. It is one layer; the permission check before retrieval is what really protects data.

## 7. PII protection (`security/pii.py`)

- **Problem:** do not send phone numbers, emails or ids to an external AI.
- **How it works:** regular expressions find the patterns and `re.subn` replaces them with `[PHONE]`, `[EMAIL]`, ... and counts them. Known student names are replaced with `[NAME]`. The same is done for retrieved documents and the model's answer.
- **Python concepts:** regex, tuples as return values, lists of rule dictionaries.
- **Security concepts:** data minimisation, privacy by design, logging counts instead of values.
- **Limits:** only known patterns; no names/addresses in free text.

## 8. AI assistant and RAG (`ai/`)

- **Problem:** answer hostel questions using hostel documents, for the right person only.
- **How it works:** build the user's allowed passages (documents, notices, mess, own complaint codes/status) → score them with a small TF-IDF style search → send the top 3 to the model (or show them in basic mode).
- **Python concepts:** `math.log`, sets, sorting with `key=`, exceptions to fall back safely.
- **Security concepts:** authorization before retrieval, least privilege (no tools), prompt isolation (`<context>` / `<question>`), safe fallback.
- **Limits:** keyword search; live LLM call not tested here.
- **Question:** *What is RAG?* → Retrieve relevant documents first, give only those to the model, so answers use real data and we control what the model can see.

## 9. Output validation (`ai/output_validation.py`)

- **Problem:** the model's answer is untrusted text.
- **How it works:** check type → remove HTML → check length → look for the system prompt (canary + 8-word overlap) → look for protected admin text (6-word overlap) → redact PII. If a serious check fails, show a fixed safe message and log `output_blocked`.
- **Python concepts:** `isinstance`, sets of word groups, `re.sub`.
- **Security concepts:** improper output handling, defence in depth, fail closed.
- **Limits:** a paraphrased leak would not match the word-overlap check.

## 10. Security monitoring (`services/events.py`, `stats.py`, `admin/security.html`)

- **Problem:** if nobody can see attacks, nobody can react.
- **How it works:** one function `log_security_event` writes a row; the dashboard counts and lists rows from the database. Nothing is hard-coded.
- **Python concepts:** SQLAlchemy queries, `timedelta`, dictionaries.
- **Security concepts:** detection and response, audit trail, privacy-aware logging.
- **Limits:** no alerts or email; admins must open the page.

---

## 11. Database design and DBMS features (`app/models/`, `app/db_extras.py`, `app/services/reports.py`)

- **Problem:** data must stay correct even when code has bugs, and the design should avoid repeated or contradictory data.
- **Why these tools:** keys and CHECK constraints for valid data, a junction table for many-to-many, views for reusable queries, triggers for rules that need other rows, indexes for speed.
- **How it works:** the models declare PK / FK / UNIQUE / CHECK / indexes. At start-up `install_db_objects` creates the views and triggers. The Python code still checks first (clear messages). The database is the last line of defence. The *DB Reports* page runs fixed SQL on the views.
- **Python concepts:** classes with `__table_args__`, relationships (`secondary`-style junction table with an extra column), dictionaries of SQL strings, `sqlalchemy.text`, context managers (`with engine.begin()`).
- **DBMS concepts:** entity / referential / domain integrity, normal forms (1NF to BCNF), many-to-many, views, triggers, indexes, ACID.
- **Limits:** triggers are SQLite only, no migrations, PostgreSQL not tested.
- **Question:** *Why a database trigger if Python already checks the room capacity?* → Python can have a bug or be bypassed (another script, a second server, direct SQL). The trigger is the last line of defence, so the data stays correct.
