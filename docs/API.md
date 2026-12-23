# API Documentation

The interactive version is available at **/docs** (Swagger UI) while the server runs in development mode.
This table is generated from the real routes of the application.

## Rules for every request
- **Authentication:** a session cookie (`hostelhub_session`, `HttpOnly`, `SameSite=Lax`) is set by login.
- **Authorization:** the role always comes from the database. A wrong role gets **403**, no login gets **401**.
- **CSRF protection:** every `POST`/`PUT`/`DELETE` to `/api/...` must include the header `X-Requested-With: HostelHub`, otherwise the answer is **403**. The JavaScript helper `api()` adds it automatically.
- **Validation:** wrong input gets **422** with a message. Rate limit exceeded gets **429**.
- All bodies are JSON.

## Endpoints

| Method | Path | Who | What it does |
|---|---|---|---|
| `POST` | `/api/auth/login` | Public | Log in (rate limited). Sets the session cookie. |
| `POST` | `/api/auth/register` | Public | Create a student account (rate limited). Always creates the `student` role. |
| `POST` | `/api/auth/logout` | Public | End the session (deleted in the database too). |
| `GET` | `/api/auth/me` | Logged in | Who am I? |
| `POST` | `/api/auth/change-password` | Logged in | Change password; other sessions are logged out. |
| `GET` | `/api/student/me` | Student | Own profile and room details. |
| `GET` | `/api/students/{student_id}` | Logged in | Student record. Students: own id only (403 otherwise). Admin: any. |
| `GET` | `/api/complaints` | Student | Own complaints. Query: `status`, `q`. |
| `POST` | `/api/complaints` | Student | Raise a complaint (rate limited). |
| `GET` | `/api/complaints/{complaint_id}` | Logged in | One complaint. Students: own only (403 otherwise). Admin: any. |
| `GET` | `/api/notices` | Logged in | Notices visible to this role (staff-only notices hidden from students). |
| `GET` | `/api/mess` | Logged in | Weekly mess menu. |
| `GET` | `/api/admin/students` | Admin | List / search students. Query: `q`. |
| `POST` | `/api/admin/students` | Admin | Add a student account (room capacity is checked). |
| `PUT` | `/api/admin/students/{student_id}` | Admin | Edit a student and/or change the room. |
| `DELETE` | `/api/admin/students/{student_id}` | Admin | Remove a student (room is freed, complaints deleted). |
| `GET` | `/api/admin/rooms` | Admin | List rooms with occupancy and occupants. |
| `POST` | `/api/admin/rooms` | Admin | Add a room. |
| `PUT` | `/api/admin/rooms/{room_id}` | Admin | Edit a room (capacity cannot go below occupancy). |
| `DELETE` | `/api/admin/rooms/{room_id}` | Admin | Delete an empty room. |
| `GET` | `/api/admin/complaints` | Admin | All complaints. Query: `status`, `priority`, `category`, `q`. |
| `PUT` | `/api/admin/complaints/{complaint_id}` | Admin | Change status and/or write a reply. |
| `GET` | `/api/admin/notices` | Admin | All notices (including staff-only). |
| `POST` | `/api/admin/notices` | Admin | Publish a notice. |
| `POST` | `/api/admin/notices/{notice_id}/toggle-pin` | Admin | Pin / unpin a notice. |
| `DELETE` | `/api/admin/notices/{notice_id}` | Admin | Delete a notice. |
| `GET` | `/api/admin/mess` | Admin | Mess menu. |
| `PUT` | `/api/admin/mess/{day}` | Admin | Update one day's meals. |
| `GET` | `/api/admin/stats` | Admin | Dashboard numbers. |
| `GET` | `/api/admin/security/summary` | Admin | Event counts (all time and last 24 hours). |
| `GET` | `/api/admin/security/events` | Admin | Security event history. Query: `type`, `limit`. |
| `GET` | `/api/admin/security/audit` | Admin | Admin audit log. Query: `limit`. |
| `GET` | `/api/admin/reports` | Admin | Six SQL reports (views, JOIN, GROUP BY, HAVING, subqueries) with the SQL text and the result rows. Takes no parameters. |
| `POST` | `/api/assistant/ask` | Logged in | Ask the assistant (rate limited). Body: `{"question": "..."}`. |


## HTML pages

| Path | Who |
|---|---|
| `/`, `/register` | Public (logged-in users are redirected to their dashboard) |
| `/student/dashboard`, `/student/complaints`, `/student/mess`, `/student/notices`, `/student/profile` | Students (admins are redirected to `/admin`) |
| `/assistant` | Any logged-in user |
| `/admin`, `/admin/students`, `/admin/rooms`, `/admin/complaints`, `/admin/notices`, `/admin/mess`, `/admin/reports`, `/admin/security` | Admins only (students get a 403 page and a security event is logged) |

## Example

```bash
# login (saves the cookie in cookies.txt)
curl -c cookies.txt -X POST http://127.0.0.1:8000/api/auth/login \
  -H "Content-Type: application/json" -H "X-Requested-With: HostelHub" \
  -d '{"email":"student@demo.com","password":"student123"}'

# ask the assistant
curl -b cookies.txt -X POST http://127.0.0.1:8000/api/assistant/ask \
  -H "Content-Type: application/json" -H "X-Requested-With: HostelHub" \
  -d '{"question":"What is the guest policy?"}'
```
