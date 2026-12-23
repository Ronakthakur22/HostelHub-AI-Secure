# 🏠 HostelHub AI Secure

**A Python-based hostel management system with AI application security.**

HostelHub started as a plain HTML/CSS/JavaScript project with fake data. This version is a real full-stack application:
a **FastAPI** backend, a **database**, real **login and roles**, and a **secure AI assistant** with prompt injection detection,
personal-information (PII) protection and output validation.

> This is a learning / portfolio project. It has automated tests and a security evaluation (see below),
> but it has **not** been professionally security-tested. Please do not call it "production-secure".

---

## ✨ Features

**Students**
- Register, log in, log out, change password
- Dashboard, profile and room details
- Raise complaints (category + priority) and track status: Pending → In Progress → Resolved
- Read admin replies, weekly mess menu, notice board
- Ask the hostel assistant (rules, mess, facilities, notices, complaint procedure, own complaint status)

**Admins**
- Dashboard with real numbers and a complaints-by-category chart
- Add / edit / remove students, search them
- Manage rooms and capacity (the system refuses to put more students in a room than it can hold)
- Manage complaints: search, filter, change status, write a reply
- Publish, pin and delete notices (everyone or staff-only), edit the mess menu
- **Security monitoring dashboard** with real logged events and an audit log

**Database (DBMS) features**
- Normalized schema (12 tables, many-to-many with a junction table, composite primary key)
- 12 CHECK constraints, foreign keys with CASCADE / SET NULL, 6 indexes (one composite)
- 2 SQL views and 4 database triggers that enforce room capacity inside the database
- **DB Reports** admin page: real SQL (JOIN, GROUP BY, HAVING, subqueries) with its results
- 26 SQL practice queries, a guided DBMS lab (ACID, locking, EXPLAIN, backup) and a backup script

**AI security**
- Secure assistant using RAG (retrieval) with **permission checks before retrieval**
- Rule-based **prompt injection detector** with risk scores (and honest limitations)
- **PII detection and redaction** before text goes to an AI service
- **AI output validation** (malformed output, HTML, leaks) with a safe fallback message
- Works without any API key (basic search mode)

---

## 🧰 Tech stack

| Part | Technology |
|---|---|
| Backend | Python, FastAPI, SQLAlchemy, Pydantic |
| Pages | Jinja2 templates + plain JavaScript (`fetch`) + the original custom CSS |
| Database | SQLite (default), PostgreSQL via `DATABASE_URL` |
| Security | bcrypt, server-side sessions, role checks, rate limiting, CSP headers |
| AI | Optional LLM through environment variables (Anthropic or OpenAI-compatible) |
| Tests | Pytest (292 tests), a jsdom browser-simulation script, a DBMS lab script |
| Other | Docker, docker-compose, Git |

---

## 🚀 Quick start

You need Python 3.10 or newer (the project was built and tested on 3.12).

```bash
# 1. get into the project folder and make a virtual environment
python -m venv .venv
source .venv/bin/activate          # Windows: .venv\Scripts\activate

# 2. install the packages
pip install -r requirements.txt

# 3. create your settings file
cp .env.example .env               # Windows: copy .env.example .env

# 4. add the demo data (6 students, rooms, complaints, notices, mess menu)
python scripts/seed_demo_data.py

# 5. start the server
uvicorn app.main:app --reload
```

Open **http://127.0.0.1:8000** in your browser. The interactive API documentation is at `/docs` (switched off when `APP_ENV=production`).

### 🔐 Demo logins (local testing only)

| Role | Email | Password |
|---|---|---|
| Student | student@demo.com | student123 |
| Admin | admin@demo.com | admin123 |

The other demo students (`priya@demo.com`, `arjun@demo.com`, ...) use the student password. Set `DEMO_ADMIN_PASSWORD` / `DEMO_STUDENT_PASSWORD` in `.env` to choose your own. The seed script refuses to run when `APP_ENV=production`.

---

## 🤖 The AI assistant

| Mode | When | What happens |
|---|---|---|
| **Basic search mode** | `LLM_PROVIDER` is empty (default) or the provider is down | The assistant finds the best matching documents and shows them. No AI model, no API key. |
| **LLM mode** | `LLM_PROVIDER`, `LLM_API_KEY` and `LLM_MODEL` are set in `.env` | The best documents are sent to the model, and its answer is validated before it is shown. |

To use an LLM, fill these in `.env` (the key never goes in the code):

```
LLM_PROVIDER=anthropic        # or: openai (any OpenAI-compatible server)
LLM_API_KEY=your-key-here
LLM_MODEL=model-name-from-your-provider-docs
```

> The request/response code is tested with a fake provider. It has **not** been run against a live provider yet, so test it once with your own key.

What every question goes through: **injection check → hide personal info → build the documents *this user* may see → retrieve → ask the model → validate the answer.** See `docs/ARCHITECTURE.md`.

---

## 🧪 Tests and evaluation

```bash
pip install -r requirements-dev.txt
python -m pytest                       # 292 tests (3 are "known limitation" markers)
python scripts/run_security_eval.py    # measures the AI security features, writes docs/AI_SECURITY_EVALUATION.md
python scripts/dbms_lab.py             # guided DBMS demo with real output, writes docs/DBMS_LAB_OUTPUT.md
python scripts/backup_db.py            # backup of the SQLite database (restore: --restore FILE)
```

Real results are in [`docs/TESTING_REPORT.md`](docs/TESTING_REPORT.md) and [`docs/AI_SECURITY_EVALUATION.md`](docs/AI_SECURITY_EVALUATION.md).
The evaluation includes the detection rate, false positive rate, false negative rate and the number of unauthorized attempts blocked,
together with the prompts the detector missed.

---

## 📁 Project structure

```
HostelHub-AI-Secure/
├── app/
│   ├── main.py            creates the app, security headers, error pages
│   ├── config.py          settings from environment variables
│   ├── database.py        database connection
│   ├── db_extras.py       SQL views and triggers
│   ├── models/            database tables (users, rooms, complaints, ...)
│   ├── schemas/           input checks with Pydantic
│   ├── routers/           the URLs (API + pages)
│   ├── services/          shared logic (room capacity, queries, events, stats)
│   ├── security/          passwords, sessions, permissions, rate limit, injection detector, PII
│   ├── ai/                assistant, retrieval (RAG), LLM client, output validation
│   ├── templates/         Jinja2 HTML pages (sidebar written once in layout.html)
│   └── static/            css + js
├── scripts/               seed_demo_data.py, run_security_eval.py, dbms_lab.py, backup_db.py, sql/queries.sql
├── tests/                 pytest tests, evaluation dataset, jsdom UI script
├── docs/                  documentation (see below)
├── legacy_frontend/       the original HTML/CSS/JS project, kept for reference
├── Dockerfile, docker-compose.yml, requirements.txt, .env.example
```

---

## 📚 Documentation

| File | Content |
|---|---|
| [docs/WHAT_CHANGED.md](docs/WHAT_CHANGED.md) | What changed from the old project and why |
| [docs/ARCHITECTURE.md](docs/ARCHITECTURE.md) | Architecture diagram, request flow, assistant flow |
| [docs/DATABASE.md](docs/DATABASE.md) | ER diagram and tables |
| [docs/DBMS_FUNDAMENTALS.md](docs/DBMS_FUNDAMENTALS.md) | **DBMS topics**: keys, normalization, SQL, ACID, indexes + 25 viva questions |
| [docs/DBMS_LAB_OUTPUT.md](docs/DBMS_LAB_OUTPUT.md) | Real output of the DBMS lab |
| [docs/API.md](docs/API.md) | All API endpoints |
| [docs/INSTALLATION.md](docs/INSTALLATION.md) | Setup guide, PostgreSQL, Docker, LLM |
| [docs/SECURITY.md](docs/SECURITY.md) | Every security measure, OWASP LLM mapping, limitations |
| [docs/MODULES.md](docs/MODULES.md) | How each module works (for viva) |
| [docs/TESTING_REPORT.md](docs/TESTING_REPORT.md) | Real test results |
| [docs/AI_SECURITY_EVALUATION.md](docs/AI_SECURITY_EVALUATION.md) | Real detection numbers |
| [docs/INTERVIEW_QUESTIONS.md](docs/INTERVIEW_QUESTIONS.md) | 30 questions with simple answers |
| [docs/PRESENTATION_SCRIPT.md](docs/PRESENTATION_SCRIPT.md) | 3-minute presentation |
| [docs/RESUME_DESCRIPTION.md](docs/RESUME_DESCRIPTION.md) | Resume / LinkedIn text |

---

## ⚠️ Known limitations

- The prompt injection detector is rule-based. It misses paraphrases, other languages and hidden text (measured in the evaluation). It is one layer, not a complete defence.
- Rate limiting lives in memory (one process). A real deployment needs a shared store such as Redis.
- No email verification or "forgot password" flow. Admins create/reset accounts.
- CSRF protection uses `SameSite` cookies plus a custom request header (no per-form tokens).
- The assistant's search is keyword based (no embeddings). PII detection is pattern based (it cannot find names or addresses written in free text, except known student names).
- Not tested here: real browsers/layout, live LLM providers, PostgreSQL, Docker.
- Database triggers are SQLite only (no PostgreSQL trigger code), and there are no migrations (Alembic). An old `hostelhub.db` must be reset once: `python scripts/seed_demo_data.py --reset`.
- The assistant's knowledge documents are **sample text**. Replace them with your hostel's real rules (they are in `scripts/seed_demo_data.py`).

---

## 👨‍💻 Built by

**[Your Name Here]**
- GitHub: [@yourusername](https://github.com/yourusername)
- LinkedIn: [Your Name](https://linkedin.com/in/yourname)

## 📄 License

MIT — free to use, modify, and share.
