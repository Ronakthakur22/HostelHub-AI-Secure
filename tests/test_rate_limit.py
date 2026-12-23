# Tests: rate limiting

from app.config import settings
from app.security import rate_limit
from app.security.rate_limit import RateLimiter
from tests.conftest import make_client, login, STUDENT_EMAIL, STUDENT_PASSWORD
from tests.helpers import count_events, get_events


def test_limiter_allows_then_blocks_then_allows_again(monkeypatch):
    clock = {"now": 1000.0}
    monkeypatch.setattr(rate_limit.time, "time", lambda: clock["now"])

    limiter = RateLimiter()
    assert limiter.is_allowed("ip1", 2, 60) is True
    assert limiter.is_allowed("ip1", 2, 60) is True
    assert limiter.is_allowed("ip1", 2, 60) is False       # third request inside 60 seconds
    assert limiter.is_allowed("ip2", 2, 60) is True        # other keys are not affected

    clock["now"] += 61                                     # a minute later
    assert limiter.is_allowed("ip1", 2, 60) is True


def test_login_is_blocked_after_too_many_attempts(anon):
    codes = [login(anon, STUDENT_EMAIL, "wrong-password-" + str(i)).status_code for i in range(7)]
    assert codes[:5] == [401] * 5
    assert codes[5:] == [429, 429]

    assert count_events("failed_login") == 5
    assert count_events("rate_limited") == 2


def test_correct_password_is_also_blocked_while_rate_limited(anon):
    for i in range(5):
        login(anon, STUDENT_EMAIL, "wrong-password-" + str(i))
    assert login(anon, STUDENT_EMAIL, STUDENT_PASSWORD).status_code == 429


def test_rate_limit_event_does_not_store_the_full_email(anon):
    for i in range(6):
        login(anon, STUDENT_EMAIL, "wrong-password-" + str(i))
    detail = get_events("rate_limited")[0]["detail"]
    assert STUDENT_EMAIL not in detail
    assert "s***@demo.com" in detail


def test_one_ip_trying_many_emails_is_limited(anon):
    settings.login_ip_max = 4
    try:
        codes = [login(anon, "user" + str(i) + "@demo.com", "whatever123").status_code for i in range(6)]
    finally:
        settings.login_ip_max = 20
    assert codes == [401, 401, 401, 401, 429, 429]


def test_registration_is_rate_limited(anon):
    settings.register_max = 2
    try:
        codes = []
        for i in range(4):
            response = anon.post("/api/auth/register", json={
                "full_name": "Person Number", "email": "p" + str(i) + "@demo.com", "password": "Strong-Pass-1",
                "course": "BCA", "year": "1st Year"})
            codes.append(response.status_code)
            anon.cookies.clear()
    finally:
        settings.register_max = 5
    assert codes == [201, 201, 429, 429]
