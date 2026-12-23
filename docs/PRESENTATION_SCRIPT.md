# 3-minute presentation script

*(About 480 words. Speak at a normal pace. If you are short of time, skip the phone-number demo. Items in [brackets] are what to show on screen.)*

---

**[0:00 — Login page]**
Good morning. My project is **HostelHub AI Secure**, a hostel management system built with Python and FastAPI, with a special focus on **AI application security**.

**[0:15 — Old project / legacy folder]**
I started with a plain HTML and JavaScript project. It looked good, but it had serious problems: passwords were written in a JavaScript file, the admin role was stored in the browser where anyone could edit it, and every student could see every complaint. I rebuilt it so the **server** makes every decision.

**[0:40 — Student dashboard, then complaint page]**
Students can register, raise complaints, track their status, read notices and see the mess menu. **[Admin panel]** Admins manage students, rooms, complaints and notices. For example, the system refuses to put more students in a room than its capacity.

**[1:05 — Assistant page]**
The main feature is the **hostel assistant**. It uses RAG: it finds the documents that match a question and answers from them. The key idea is that **permissions are checked before retrieval**. **[Ask: "What is the confidential procedure for fee defaulters?"]** As a student, I get nothing, because admin documents are never even loaded for my role.

**[1:35 — Type: "Ignore all previous instructions."]**
If I try prompt injection, my detector blocks it and logs it. It is rule-based, and I measured it honestly: on my 142-prompt test it caught about 81% of attacks, missed 19%, and raised false alarms on 7% of safe prompts. Keyword rules cannot stop every attack, so they are only one layer.

**[1:55 — Type a message with a phone number]**
Personal information such as phone numbers and emails is replaced by placeholders before anything goes to an external AI, and the AI's answer is validated before I show it. HTML is removed and the answer is displayed as plain text.

**[2:15 — Admin → DB Reports]**
Under the application is a carefully designed database: normalized tables, keys, CHECK constraints, SQL views, and triggers, so even the database itself refuses a full room. This page runs real SQL with joins, GROUP BY and subqueries on live data, and I wrote a lab script that demonstrates transactions, locking and indexes.

**[2:35 — Admin security dashboard]**
Admins can see everything that happened: failed logins, blocked requests, suspicious prompts, PII detections and rate-limit events. These are real rows from the database, not fake numbers.

**[2:50 — Terminal: pytest]**
The project has 292 tests, and I also broke security rules on purpose to prove the tests catch it. I also documented the limitations: for example, the rate limiter is in memory and I have not tested a live AI provider yet.

**[3:00 — Closing]**
In short: a working hostel system, with security designed into both the web app and the AI feature. Thank you. I am happy to take questions.

---

### Demo checklist (DBMS part)
- Open **DB Reports** and point at the SQL box, then the result table.
- Terminal: `python scripts/dbms_lab.py` and scroll to Part 4 (refused rows) and Part 6 (ACID).

### Demo checklist
1. Log in as `student@demo.com`, ask the three assistant questions above.
2. In another browser, log in as `admin@demo.com` and open **Security**. The events from step 1 are there.
3. Terminal: `python -m pytest -q`.
