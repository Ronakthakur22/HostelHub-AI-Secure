# Small helper functions used in many files

import re
from datetime import datetime, timezone
from zoneinfo import ZoneInfo

from app.config import settings


def now_utc():
    # current time in UTC. We remove tzinfo because SQLite does not store time zones
    return datetime.now(timezone.utc).replace(tzinfo=None)


def today_name():
    # returns "Monday", "Tuesday"... using the hostel's own time zone
    return datetime.now(ZoneInfo(settings.timezone)).strftime("%A")


def clean_text(text):
    # remove hidden control characters and extra spaces from user input
    if text is None:
        return ""
    text = re.sub(r"[\x00-\x08\x0b\x0c\x0e-\x1f\x7f]", "", str(text))
    return text.strip()


def mask_email(email):
    # "rahul@demo.com" -> "r***@demo.com"  (so logs do not store full emails)
    if "@" not in email:
        return "***"
    name, domain = email.split("@", 1)
    return name[:1] + "***@" + domain


def format_dt(value):
    # used in templates: {{ something | dt }}
    if value is None:
        return "—"
    return value.strftime("%d %b %Y, %H:%M")


def format_date(value):
    if value is None:
        return "—"
    return value.strftime("%d %b %Y")


def get_initials(name):
    # "Rahul Sharma" -> "RS"
    words = [w for w in name.split(" ") if w]
    return "".join(w[0] for w in words[:2]).upper()
