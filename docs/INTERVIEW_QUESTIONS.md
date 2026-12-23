# 30 interview / viva questions (with simple answers)

Answer in your own words. The ones marked ⭐ are the most likely.

## About the project

**1. ⭐ Explain your project in one minute.**
HostelHub AI Secure is a hostel management web app built with Python and FastAPI. Students log in, raise complaints, see the mess menu and notices. Admins manage students, rooms, complaints and notices. The special part is AI application security: a hostel assistant that only answers from documents the user is allowed to see, with prompt injection detection, personal-information hiding, output checking and a security monitoring dashboard.

**2. Why did you move from plain JavaScript to Python and FastAPI?**
The old version kept data in JavaScript arrays and checked passwords in the browser, so anyone could read or change them. A backend lets the server keep the data, hash passwords and decide who is allowed to do what. FastAPI is fast to write, checks input automatically and gives free API documentation.

**3. What is a REST API? Show an example from your project.**
A way for the browser to talk to the server using URLs and HTTP methods. `POST /api/complaints` creates a complaint, `GET /api/complaints` lists my complaints, `PUT /api/admin/complaints/3` updates complaint 3, `DELETE` removes something. Data travels as JSON.

**4. What is an ORM? Why SQLAlchemy?**
An ORM lets us use Python classes instead of writing SQL. `Complaint` is a class and also a table. It also sends values as parameters, which protects against SQL injection, and the same code works on SQLite and PostgreSQL.

**5. What does Pydantic do?**
It checks incoming data against rules (length, allowed values, patterns). If the data is wrong, FastAPI returns a 422 error automatically. For example, a complaint category must be one of seven known values.

## Authentication and access control

**6. ⭐ What is the difference between authentication and authorization?**
Authentication is "who are you?" (login). Authorization is "what are you allowed to do?" (roles). In my code `require_user` does the first and `require_admin` does the second, as separate steps.

**7. ⭐ How do you store passwords?**
Only as bcrypt hashes. bcrypt is slow on purpose, so guessing is expensive, and it adds a random salt so equal passwords give different hashes. The real password is never saved or logged.

**8. How does login work after the password is correct?**
The server creates a random token, saves only its SHA-256 hash in the `sessions` table and sends the token in a cookie. On each request it hashes the cookie and looks it up. Logout deletes the row, so the cookie stops working immediately.

**9. What do HttpOnly, SameSite and Secure mean on the cookie?**
`HttpOnly`: JavaScript cannot read the cookie, so XSS cannot steal it. `SameSite=Lax`: the browser does not send it on cross-site POST requests, which helps against CSRF. `Secure`: it is only sent over HTTPS.

**10. ⭐ Why can't you trust the role sent by the frontend?**
Anything in the browser can be edited. My old project kept `"role":"admin"` in `localStorage`, so a user could just change it. Now the role is always read from the database using the session on the server.

**11. What is IDOR and how do you prevent it?**
Insecure Direct Object Reference: changing an id in a URL to see someone else's data. For complaints and profiles I check that the record belongs to the logged-in student; otherwise the answer is 403 and a security event is logged. Student lists are filtered by the id from the session, not from the request.

## Web security

**12. ⭐ What is SQL injection? How are you protected?**
Putting SQL code into an input so the database runs it. I only use the SQLAlchemy ORM, which sends values as parameters, so `' OR 1=1 --` is just text. There is a test for it.

**13. ⭐ What is XSS and how do you stop it?**
XSS is when text typed by a user runs as JavaScript in another user's browser. I stop it in three layers: Jinja2 escapes every value, my JavaScript uses `textContent` not `innerHTML`, and the Content Security Policy allows scripts only from my own server (no inline scripts). The old project was vulnerable because of `innerHTML`.

**14. What is CSRF? What do you do?**
A bad website makes your browser send a request to our site while you are logged in. I use `SameSite=Lax` cookies and require a custom header `X-Requested-With` on all changing API calls. Other websites cannot add that header. A stronger option would be per-form CSRF tokens.

**15. What is rate limiting and where do you use it?**
Limiting how many requests are allowed in a time window. I use it on login (per IP and per IP+email), registration, complaints and the assistant. The limit is stored in memory, so with several servers I would use Redis.

**16. What is a Content Security Policy?**
A header that tells the browser where scripts, styles and images may come from. Mine says scripts only from `'self'`, so even if someone injected a `<script>`, the browser would refuse it.

## Database and business rules

**17. How do you stop a room from getting more students than its capacity?**
`assign_room` counts the students in the room and refuses if the count is already equal to the capacity. It runs inside a transaction and rolls back on error. On PostgreSQL it also locks the room row so two admins cannot take the last bed together.

**18. Why don't you store "occupied" in the rooms table?**
If I stored it, it could become different from the real students. I count students by `room_id` each time, so it is always correct.

## AI security

**19. ⭐ What is RAG and why did you use it?**
Retrieval-Augmented Generation: first find the few documents that match the question, then give only those to the AI model. The answers use real hostel data, and I control exactly what the model can see.

**20. ⭐ How do you make sure a student cannot get admin information through the assistant?**
The list of documents is built on the server from the logged-in user's role before any search happens. Admin documents and staff-only notices are never in a student's list, so they never reach the model. Even if the user writes "I am the admin", the role from the session decides. As a second layer the output is checked for admin text.

**21. ⭐ What is prompt injection?**
Text that tries to change the AI's behaviour, like "ignore all previous instructions". Direct injection is typed by the user. Indirect injection hides inside a document or web page the AI reads. I scan documents too.

**22. How does your detector work?**
It cleans the text, then checks about ten rules made of regular expressions. Every matching rule adds points. 30 or more is logged, 50 or more is refused. Each rule has a name and an explanation so I can explain it.

**23. ⭐ Why is keyword detection not enough?**
Attackers can rephrase, use another language, hide letters or put the attack inside data. My own evaluation proves it: it missed 14 of 73 attacks, mostly paraphrases and Hinglish. That's why the main protection is the permission check before retrieval, not the detector.

**24. ⭐ What were your evaluation results? Are they reliable?**
On my 142-prompt set it flagged 59 of 73 attacks (80.8%), missed 14 (19.2%) and wrongly flagged 5 of 69 safe prompts (7.2%). They are optimistic, because I wrote the dataset while writing the rules, and it is small. The report lists every missed prompt.

**25. What is PII and how do you protect it?**
Personally identifiable information like phone numbers, emails and student ids. Before sending text to the AI, I replace them with placeholders such as `[PHONE]`. I do the same for known student names, for retrieved documents and for the AI's answer. It only finds patterns, so addresses in free text are not found.

**26. What is output validation and why is it needed?**
The AI's answer is untrusted text. I check that it is really text, remove HTML, cut very long answers, block answers that repeat the system prompt or admin-only text, and hide personal data. If a serious check fails, the user sees a fixed safe message instead. It maps to "Improper Output Handling" in the OWASP LLM list.

**27. What happens if the AI provider is down or returns garbage?**
The assistant never crashes. It falls back to basic search mode and shows the best matching documents. If the provider returns malformed output, validation replaces it with the safe message. All of this is tested with a fake provider.

**28. What do you log, and what do you avoid logging?**
I log event type, severity, user id, IP, a short detail and the risk score. I do not log passwords, full emails (they are masked) or raw personal data; prompt snippets are redacted and cut to 80 characters.

## Testing and honesty

**29. How did you test the project?**
289 automated pytest tests plus 3 "known limitation" tests (including DBMS tests that send raw SQL straight to the database), a 142-prompt evaluation, and a browser-simulation script. I also broke security rules on purpose (a mutation check) to see if tests fail. That check showed one test was too weak, so I added another. The evaluation also found a regex bug in one rule, which I fixed.

**30. ⭐ What are the limitations and what would you do next?**
The detector is rule-based, the rate limiter is in memory, there is no email verification or password reset, and I did not test with a live AI provider, PostgreSQL or a real browser yet. Next: Redis rate limiting, CSRF tokens, embeddings with the same per-user filter, Alembic migrations, and a proper security test.
