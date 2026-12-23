# Installation guide

## 1. Requirements
- Python 3.10 or newer (built and tested with 3.12.3)
- Git (optional)
- Node.js only if you want to run the optional browser-simulation test

## 2. Run it locally (SQLite)

```bash
python -m venv .venv
source .venv/bin/activate              # Windows: .venv\Scripts\activate
pip install -r requirements.txt
cp .env.example .env                   # Windows: copy .env.example .env
python scripts/seed_demo_data.py       # demo data (add --reset to start again)
uvicorn app.main:app --reload
```

Open http://127.0.0.1:8000. Demo logins are in the README.

**Common problems**

| Problem | Fix |
|---|---|
| `ModuleNotFoundError: app` | Run the commands from the project folder (where `app/` is) |
| `The database already has users` | Use `python scripts/seed_demo_data.py --reset` |
| Login works but the next page shows the login again | `COOKIE_SECURE=true` while using plain `http://`. Set it to `false` for local use |
| Too many login attempts | Wait one minute (rate limit) or restart the server |
| Changed a table and the app crashes | There are no migrations. Delete `hostelhub.db` and seed again (development only) |
| Warning: "database was created by an older version" | Run `python scripts/seed_demo_data.py --reset` once (the schema changed when the DBMS features were added) |

## 3. Turn on a real AI model (optional)

1. Get an API key from your provider.
2. Edit `.env`:
   ```
   LLM_PROVIDER=anthropic        # or openai
   LLM_API_KEY=...
   LLM_MODEL=...                 # exact model name from the provider's documentation
   ```
3. Restart the server and ask something on the Assistant page. The little note under the answer shows if the model was used.
4. If the provider fails, the assistant automatically falls back to basic search mode.

Never put the key in the code or in Git. `.env` is in `.gitignore`.

## 4. PostgreSQL

1. Create a database and a user.
2. `pip install -r requirements.txt` (includes `psycopg2-binary`).
3. In `.env`: `DATABASE_URL=postgresql+psycopg2://USER:PASSWORD@localhost:5432/hostelhub`
4. Start the server (tables are created automatically).

*(The code is database independent through SQLAlchemy, but it was only run on SQLite here.)*

## 5. Docker

```bash
cp .env.example .env      # set POSTGRES_PASSWORD (letters and numbers only)
docker compose up --build
```
Open http://localhost:8000. For demo data: `docker compose run --rm web python scripts/seed_demo_data.py` (needs `APP_ENV=development`).

*(The Docker files were written but could not be run where the project was built. Please test them once.)*

## 6. Before putting it on the internet

- `APP_ENV=production` (hides `/docs`, hides the demo hint, blocks the seed script)
- Use HTTPS (a reverse proxy such as nginx or Caddy) and set `COOKIE_SECURE=true`
- Do not use the demo accounts. Create real admin accounts
- Use PostgreSQL and a strong database password
- Replace the in-memory rate limiter with a shared one (Redis) if you run more than one worker
- Read the limitations in `docs/SECURITY.md`
