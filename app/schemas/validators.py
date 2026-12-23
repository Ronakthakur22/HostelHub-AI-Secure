# Small checking functions used by the Pydantic schemas.
# Each one returns the cleaned value, or raises ValueError (Pydantic turns it into a 422 error).

import re

from app.constants import YEARS
from app.security.passwords import check_password_strength
from app.utils import clean_text

NAME_PATTERN = re.compile(r"^[A-Za-z][A-Za-z .'-]{1,99}$")
EMAIL_PATTERN = re.compile(r"^[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}$")
PHONE_PATTERN = re.compile(r"^[6-9]\d{9}$")
COURSE_PATTERN = re.compile(r"^[A-Za-z0-9 .&()/,-]{2,60}$")
ROOM_CODE_PATTERN = re.compile(r"^[A-Za-z0-9-]{1,10}$")


def check_name(value):
    value = clean_text(value)
    if not NAME_PATTERN.match(value):
        raise ValueError("Name must be 2-100 characters (letters, spaces, . ' - only)")
    return value


def check_email(value):
    value = clean_text(value).lower()
    if len(value) > 254 or not EMAIL_PATTERN.match(value):
        raise ValueError("Enter a valid email address")
    return value


def check_phone(value):
    value = clean_text(value)
    if value == "":
        return ""
    if not PHONE_PATTERN.match(value):
        raise ValueError("Contact number must be 10 digits")
    return value


def check_course(value):
    value = clean_text(value)
    if not COURSE_PATTERN.match(value):
        raise ValueError("Course must be 2-60 characters")
    return value


def check_year(value):
    value = clean_text(value)
    if value not in YEARS:
        raise ValueError("Year must be one of: " + ", ".join(YEARS))
    return value


def check_room_code(value):
    value = clean_text(value).upper()
    if value == "":
        return ""
    if not ROOM_CODE_PATTERN.match(value):
        raise ValueError("Room code can only have letters, numbers and -")
    return value


def check_password(value):
    error = check_password_strength(value)
    if error is not None:
        raise ValueError(error)
    return value
