# ================================================
# passwords.py - hashing and checking passwords
# We use bcrypt. It is slow ON PURPOSE so hackers cannot guess fast.
# We never store the real password, only the hash.
# ================================================

import bcrypt

from app.config import settings

# a few passwords that are too easy to guess
COMMON_PASSWORDS = {
    "password", "password1", "password123", "12345678", "123456789",
    "qwerty123", "iloveyou1", "admin123456", "welcome123",
}


def hash_password(password):
    password_bytes = password.encode("utf-8")
    salt = bcrypt.gensalt(rounds=settings.bcrypt_rounds)   # salt = random extra data
    return bcrypt.hashpw(password_bytes, salt).decode("utf-8")


def verify_password(password, password_hash):
    password_bytes = password.encode("utf-8")
    # bcrypt only reads the first 72 bytes, so longer passwords are not allowed
    if len(password_bytes) > 72:
        return False
    try:
        return bcrypt.checkpw(password_bytes, password_hash.encode("utf-8"))
    except ValueError:
        return False


# used to waste the same time when the email does not exist
# (so an attacker cannot find out which emails are registered by measuring time)
DUMMY_HASH = hash_password("this-is-not-a-real-password-1")


def check_password_strength(password):
    # returns an error message, or None if the password is OK
    if len(password) < 8:
        return "Password must be at least 8 characters"
    if len(password.encode("utf-8")) > 72:
        return "Password is too long (maximum 72 bytes)"
    if not any(ch.isalpha() for ch in password):
        return "Password must contain at least one letter"
    if not any(ch.isdigit() for ch in password):
        return "Password must contain at least one number"
    if password.lower() in COMMON_PASSWORDS:
        return "This password is too common. Choose another one"
    return None
