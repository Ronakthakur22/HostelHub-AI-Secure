# ================================================
# pii.py - find and hide personal information (PII)
# PII = Personally Identifiable Information (phone, email, ID numbers...)
#
# We replace it with a placeholder BEFORE sending text to an external AI:
#   "call me on 9876543210"  ->  "call me on [PHONE]"
#
# Limitation: regular expressions only find patterns we wrote.
# They cannot find a name or address written in free text.
# ================================================

import re

PII_RULES = [
    {
        "name": "email",
        "pattern": re.compile(r"[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}"),
        "placeholder": "[EMAIL]",
    },
    {
        # Indian mobile numbers: 10 digits starting with 6-9, optional +91 / 91 / 0
        "name": "phone",
        "pattern": re.compile(r"(?<!\d)(?:\+?91[\s-]?|0)?[6-9]\d{4}[\s-]?\d{5}(?!\d)"),
        "placeholder": "[PHONE]",
    },
    {
        # 12 digit ID numbers (Aadhaar style), like 2345 6789 0123
        "name": "id_number",
        "pattern": re.compile(r"(?<!\d)[2-9]\d{3}\s?\d{4}\s?\d{4}(?!\d)"),
        "placeholder": "[ID_NUMBER]",
    },
    {
        # hostel student ids like S001
        "name": "student_id",
        "pattern": re.compile(r"\bS\d{3,6}\b", re.IGNORECASE),
        "placeholder": "[STUDENT_ID]",
    },
]

# extra rules added by the project owner (see add_custom_rule)
CUSTOM_RULES = []


def add_custom_rule(name, regex, placeholder):
    # example: add_custom_rule("roll_no", r"\b2\d{2}[A-Z]{3}\d{3}\b", "[ROLL_NO]")
    CUSTOM_RULES.append({
        "name": name,
        "pattern": re.compile(regex),
        "placeholder": placeholder,
    })


def clear_custom_rules():
    CUSTOM_RULES.clear()


def all_rules():
    return PII_RULES + CUSTOM_RULES


def find_pii(text):
    # returns a list like [{"type": "phone", "start": 5, "end": 15}]
    found = []
    for rule in all_rules():
        for match in rule["pattern"].finditer(text or ""):
            found.append({"type": rule["name"], "start": match.start(), "end": match.end()})
    return found


def contains_pii(text):
    return len(find_pii(text)) > 0


def redact_pii(text):
    # returns (new_text, counts)   counts example: {"phone": 1, "email": 2}
    counts = {}
    result = text or ""
    for rule in all_rules():
        result, number = rule["pattern"].subn(rule["placeholder"], result)
        if number > 0:
            counts[rule["name"]] = number
    return result, counts


def redact_names(text, names):
    # hide known person names (for example all student names from the database)
    counts = 0
    result = text or ""
    for name in names:
        if len(name) < 3:
            continue
        result, number = re.subn(re.escape(name), "[NAME]", result, flags=re.IGNORECASE)
        counts += number
    return result, counts
