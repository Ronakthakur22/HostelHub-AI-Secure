# Resume / LinkedIn description

## Short version (project title line)
**HostelHub AI Secure** — Full-stack hostel management system in Python (FastAPI, SQLAlchemy) with a permission-aware AI assistant, prompt-injection detection, PII redaction and a security monitoring dashboard.

## Resume bullets (pick 3 or 4)

- Built a full-stack hostel management system with **FastAPI, SQLAlchemy, Jinja2 and SQLite/PostgreSQL**: student registration and login, complaint tracking, room allocation with capacity rules, notices, mess menu and an admin panel (34 REST endpoints).
- Designed a **normalized relational schema** (12 tables, many-to-many junction table, BCNF except one intentional audit snapshot) with **12 CHECK constraints, composite and foreign-key indexes, SQL views and triggers** that enforce room capacity inside the database. Wrote 26 SQL practice queries and a lab that demonstrates ACID, locking, `EXPLAIN` and backup/recovery.
- Implemented **bcrypt password hashing, server-side sessions (hashed tokens), role-based access control and rate limiting**; protected against SQL injection, XSS and CSRF (escaping, Content Security Policy, SameSite cookies, request-header check).
- Designed a **secure RAG assistant** where documents are filtered by the user's role *before* retrieval, personal data is redacted before any LLM call, and model output is validated (HTML removal, leak detection, safe fallback). Mapped controls to the **OWASP Top 10 for LLM Applications**.
- Wrote a rule-based **prompt-injection detector** and evaluated it on a 142-prompt dataset: **80.8% detection, 19.2% false negatives, 7.2% false positives**, and documented its limits (paraphrases, other languages).
- Wrote **292 automated pytest tests** (including 69 unauthorized-access attempts, all blocked in the evaluation) and used mutation-style checks to confirm tests fail when security rules are broken.

## LinkedIn post (draft)

I just finished my biggest project so far: **HostelHub AI Secure** 🏠🔐

It began as a plain HTML/JS hostel app with fake data. I rebuilt it with Python + FastAPI and made **security** the main goal:
✅ real login, hashed passwords, roles
✅ an AI assistant that can only read what *you* are allowed to see
✅ prompt-injection detection, PII redaction, output validation
✅ a security dashboard built from real logged events
✅ 292 tests and an honest evaluation: the detector misses about 19.2% of my test attacks, which is exactly why I did not rely on it alone

The biggest lesson: **keyword filters do not stop prompt injection. Permissions and design do.**

GitHub: [link]  #Python #FastAPI #AISecurity #OWASP #Cybersecurity

## Tips
- Only claim what you can explain. Be ready for: "Why is the detector not enough?" (see `INTERVIEW_QUESTIONS.md`).
- Say "tested with automated tests and my own evaluation", not "production-secure".
- Replace `[link]` with your GitHub URL after you push.
