# Testing Report

_Generated from a real run of `python -m pytest` on 23 December 2026, 06:07 (Python 3.12.3). Nothing here is estimated._

## Result

**289 passed, 3 expected failures (xfail), 0 failed** out of 292 tests.

The 3 "xfail" tests are on purpose. They are attacks that the keyword rules are *known* to miss (a paraphrase, Hinglish, and spaced-out letters). They are marked `strict`, so if someone improves the detector and they start passing, the test run will tell us.

## Results per test file

| File | Tests | Passed | xfail | Failed | What it covers |
|---|---|---|---|---|---|
| `test_access_control.py` | 50 | 50 | 0 | 0 | Unauthorized admin endpoint access (18 endpoints x 2), student access to another student's records, page redirects, role from database |
| `test_assistant.py` | 32 | 32 | 0 | 0 | Role restrictions, own-data-only, injection blocking, PII hidden before AI call, provider failure fallback, output checks, rate limit |
| `test_auth.py` | 20 | 20 | 0 | 0 | Student login, admin login, invalid login, logout, registration, password hashing, sessions, CSRF header, security headers |
| `test_complaints.py` | 12 | 12 | 0 | 0 | Complaint creation, validation, status updates, admin responses, search and filters, SQL injection text, complaint rate limit |
| `test_dbms.py` | 48 | 48 | 0 | 0 | **DBMS:** CHECK / UNIQUE / NOT NULL / FOREIGN KEY with raw SQL, cascades, 4 triggers, views, normalization, indexes, ACID, locking, the 26 SQL practice queries, backup and restore |
| `test_llm_client.py` | 13 | 13 | 0 | 0 | Provider request/response parsing, errors become safe fallback (no real internet calls) |
| `test_output_validation.py` | 12 | 12 | 0 | 0 | Malformed output, HTML removal, length, system prompt leak, protected information leak, PII in output |
| `test_pages.py` | 26 | 26 | 0 | 0 | All pages open, XSS escaping everywhere, no inline scripts, caching headers |
| `test_pii.py` | 11 | 11 | 0 | 0 | Phone / email / student id / id number detection, redaction, before-and-after, custom rules, name hiding |
| `test_prompt_injection.py` | 28 | 25 | 3 | 0 | Detection rules, the 4 required examples, risk levels, obfuscation, near-miss sentences, known limitations (xfail) |
| `test_rate_limit.py` | 6 | 6 | 0 | 0 | Limiter logic, login limit, IP limit, registration limit |
| `test_reports.py` | 6 | 6 | 0 | 0 | **DBMS:** DB Reports page and API (admin only, numbers match the data, no user input in the SQL) |
| `test_rooms.py` | 15 | 15 | 0 | 0 | Room capacity limits, moving students, removing students, room CRUD, student CRUD, audit log, notices and mess management |
| `test_security_dashboard.py` | 9 | 9 | 0 | 0 | Dashboard counts match real events, filters, escaping, admin-only |
| `test_security_eval.py` | 4 | 4 | 0 | 0 | Evaluation metric calculation and dataset checks |

## Required tests from the project plan

| Requirement | Where |
|---|---|
| Student login | `test_auth.py::test_student_login_success` |
| Admin login | `test_auth.py::test_admin_login_success` |
| Invalid login | `test_auth.py::test_invalid_login_*` |
| Unauthorized admin endpoint access | `test_access_control.py::test_student_cannot_use_admin_endpoints`, `test_anonymous_cannot_use_admin_endpoints` |
| Student access to another student's records | `test_access_control.py::test_student_cannot_read_another_students_*` |
| Complaint creation and status updates | `test_complaints.py` |
| Room capacity restrictions | `test_rooms.py` (Python rule) and `test_dbms.py` (database trigger) |
| Prompt injection detection | `test_prompt_injection.py` |
| PII detection and redaction | `test_pii.py` |
| AI assistant role restrictions | `test_assistant.py` (role restriction section) |
| AI output validation | `test_output_validation.py`, `test_assistant.py` |
| Rate limiting | `test_rate_limit.py` |
| DBMS fundamentals | `test_dbms.py`, `test_reports.py` |

## Extra checks I did by hand (not part of pytest)

1. **Breaking the security on purpose** (mutation check). To see if the tests really protect the project, I temporarily broke rules and ran the tests:

   | What I broke | Tests that failed |
   |---|---|
   | Students could read admin documents in the assistant | 3 tests in `test_assistant.py` |
   | The admin role check was removed | 20 tests in `test_access_control.py` |
   | Students could see everyone's complaints | 6 tests |
   | The 4 database triggers were not installed | 5 tests in `test_dbms.py` / `test_reports.py` |
   | Foreign keys switched off (`PRAGMA foreign_keys=OFF`) | 3 tests in `test_dbms.py` |
   | The `rooms.capacity` CHECK constraint removed | 4 tests in `test_dbms.py` |
   | An index (`ix_complaints_student_id`) removed | 2 tests in `test_dbms.py` |

   After each check I restored the code and the full suite passed again. (The first check showed that one test was too weak, so I added `test_admin_text_is_never_sent_to_the_llm_for_a_student`.)

2. **Real server over HTTP** with `uvicorn` and `curl`: login, cookie flags (`HttpOnly`, `SameSite`), missing-header rejection, role redirects, static files, assistant blocking, the DB Reports page.

3. **Browser behaviour in a simulated DOM (jsdom)**: `tests/ui/ui_flow_test.js` opens the real pages from a running server and clicks/submits them. **30 of 30 checks passed** (also after the DBMS upgrade): login errors, complaint form, HTML typed by a user shown as text, assistant chat, admin add/edit/remove student, mark resolved, reply, add room, post notice, save mess menu, logout, mobile menu button. To repeat it: start the server, `npm install jsdom`, then `node tests/ui/ui_flow_test.js`.

4. All 12 JavaScript files pass `node --check`, and every element id / `data-` attribute used by the JavaScript exists in the HTML templates.

5. **DBMS lab** (`python scripts/dbms_lab.py`): every demonstration ran and its real output is saved in `docs/DBMS_LAB_OUTPUT.md`. One bug was found and fixed while writing it: the `EXPLAIN QUERY PLAN` demo showed a stale plan because Python caches prepared statements, so the lab now asks for each plan on a new connection.

## What was NOT tested

- **No real browser.** jsdom does not do layout or CSS, so I have not seen the pages on a screen. Please open every page once on a laptop and a phone.
- **Real AI providers.** No API key was used. Request building and response parsing are tested with a fake `httpx.post`, but a live call to Anthropic or an OpenAI-compatible server has not been run.
- **PostgreSQL and Docker.** The code runs on SQLite here. PostgreSQL support (via the `DATABASE_URL`) and the `Dockerfile` / `docker-compose.yml` have not been run in this environment. The 4 triggers are SQLite only. The views and CHECK constraints are standard SQL but untested on PostgreSQL.
- **Load / penetration testing.** No professional security test was done. See `docs/SECURITY.md` for known limitations.
