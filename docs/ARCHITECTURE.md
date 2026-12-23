# Architecture

## Big picture

```mermaid
flowchart LR
    B[Browser<br/>HTML + CSS + JS] -->|page request| P[Page routes<br/>Jinja2 templates]
    B -->|fetch JSON| A[API routes<br/>FastAPI routers]
    P --> D[Dependencies<br/>login + role check]
    A --> D
    D --> S[Services<br/>room rules, queries, events]
    A --> AI[AI package<br/>assistant, retrieval,<br/>output validation]
    S --> M[(Database<br/>SQLAlchemy models<br/>SQLite / PostgreSQL)]
    AI --> M
    AI -->|optional| L[LLM provider<br/>API key from .env]
    D --> E[(security_events<br/>audit_logs)]
    AI --> E
```

**Why this shape?** The old project did everything in the browser. Now the browser only shows things and sends requests.
Every decision (who are you? may you do this? is the room full?) is made on the server, where the user cannot change it.

## Folder responsibilities

| Folder | Job | Example |
|---|---|---|
| `routers/` | The URLs. Thin: check input, call a service, return the result | `admin_rooms.py` |
| `schemas/` | Check the shape of incoming data (Pydantic) | `ComplaintCreate` |
| `models/` | The database tables | `Complaint` |
| `services/` | Logic used in more than one place | `room_service.assign_room` |
| `security/` | Everything about trust: passwords, sessions, permissions, rate limit, injection, PII | `dependencies.py` |
| `ai/` | The assistant | `assistant.py` |
| `templates/` + `static/` | What the browser shows | `layout.html` |

Small improvements compared with the first suggested structure: a `config.py` (all settings from `.env` in one place),
`scripts/` for the seed data and evaluation, and `tests/security_eval/` for the prompt dataset.

## What happens when a student opens "My Complaints"

1. Browser asks `GET /student/complaints` and sends the session cookie.
2. `page_student` (a dependency) hashes the cookie token, finds the session row, loads the user, checks it has not expired and the role is `student`. No cookie → redirect to the login page.
3. The route asks `find_complaints(db, student_id=user.student.id)`. **The id comes from the session, not from the URL**, so a student cannot ask for someone else's.
4. Jinja2 fills the template. Every value is escaped automatically.
5. The response carries security headers (`Content-Security-Policy`, `X-Frame-Options`, `Cache-Control: no-store`, ...).

## What happens when a student asks the assistant a question

```mermaid
flowchart TD
    Q[Question from the logged-in user] --> R{Rate limit OK?}
    R -- no --> R429[429 + event: rate_limited]
    R -- yes --> I[1. Prompt injection check]
    I -- score >= 50 --> BL[Refuse with a fixed message<br/>+ event: suspicious_prompt]
    I -- 30 to 49 --> LG[Log event, continue]
    I -- below 30 --> PI
    LG --> PI[2. Hide PII and known student names]
    PI --> PA[3. Build the documents THIS user may see<br/>role comes from the session]
    PA --> SC[Skip documents that contain injection text]
    SC --> RT[4. Retrieve the best 3 documents]
    RT -- none found --> NI[Polite 'no information' message]
    RT --> LL{5. LLM available?}
    LL -- yes --> CALL[Send context + question to the model]
    LL -- no / error --> FB[Basic search mode:<br/>show the matching documents]
    CALL --> V
    FB --> V[6. Validate the output]
    V -- text ok --> OUT[Plain text to the browser<br/>shown with textContent]
    V -- leak / malformed --> SAFE[Fixed safe message<br/>+ event: output_blocked]
```

The important idea: **the model never sees anything the user is not allowed to see**, because step 3 only loads allowed documents.
The injection detector (step 1) is an extra layer, not the main protection.

## Layers of defence

| Layer | Stops | File |
|---|---|---|
| Session + role from the database | Anonymous users, fake roles | `security/dependencies.py` |
| Own-data queries | Students reading others' data | `services/queries.py`, `routers/student_api.py` |
| Rate limiting | Password guessing, abuse, AI cost | `security/rate_limit.py` |
| Injection detector | Obvious attacks (logs them) | `security/prompt_injection.py` |
| Permission-filtered retrieval | Admin data reaching the model | `ai/retrieval.py` |
| PII redaction | Personal data going to an external AI | `security/pii.py` |
| Output validation | Leaks, HTML, malformed output | `ai/output_validation.py` |
| Escaping + CSP | XSS | templates, `main.py` |
| Security events + audit log | Nothing is invisible | `services/events.py` |
