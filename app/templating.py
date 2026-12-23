# Jinja2 templates. Jinja escapes every {{ value }} automatically,
# so <script> typed by a user is shown as text and never runs (XSS protection).

from pathlib import Path

from fastapi.templating import Jinja2Templates

from app.utils import format_dt, format_date, get_initials

BASE_DIR = Path(__file__).resolve().parent

templates = Jinja2Templates(directory=str(BASE_DIR / "templates"))
templates.env.filters["dt"] = format_dt
templates.env.filters["d"] = format_date
templates.env.filters["initials"] = get_initials
