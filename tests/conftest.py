# ================================================
# conftest.py - shared test setup (pytest reads this file automatically)
# Every test gets a fresh, empty database filled with the demo data.
# ================================================

import os
import sys

# These settings must be set BEFORE the app is imported.
TEST_DB = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "test_hostelhub.db")
os.environ["DATABASE_URL"] = "sqlite:///" + TEST_DB
os.environ["BCRYPT_ROUNDS"] = "4"                    # fast hashing for tests
os.environ["APP_ENV"] = "development"
os.environ["LLM_PROVIDER"] = ""                      # tests never call a real AI provider
os.environ["LLM_API_KEY"] = ""
os.environ["DEMO_ADMIN_PASSWORD"] = "Admin-Test-123"
os.environ["DEMO_STUDENT_PASSWORD"] = "Student-Test-123"
for name, value in {"COOKIE_SECURE": "false", "SESSION_HOURS": "8", "TIMEZONE": "Asia/Kolkata",
                    "LOGIN_MAX_ATTEMPTS": "5", "LOGIN_IP_MAX": "20", "LOGIN_WINDOW_SECONDS": "60",
                    "REGISTER_MAX": "5", "REGISTER_WINDOW_SECONDS": "3600",
                    "COMPLAINT_MAX": "10", "COMPLAINT_WINDOW_SECONDS": "3600",
                    "ASSISTANT_MAX": "10", "ASSISTANT_WINDOW_SECONDS": "60",
                    "INJECTION_FLAG_SCORE": "30", "INJECTION_BLOCK_SCORE": "50"}.items():
    os.environ[name] = value                         # so a developer's .env cannot change test results
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import pytest                                         # noqa: E402
from fastapi.testclient import TestClient            # noqa: E402

from app.config import settings                       # noqa: E402
from app.database import Base, engine, SessionLocal   # noqa: E402
from app.db_extras import install_db_objects         # noqa: E402
from app.main import app                              # noqa: E402
from app.security.rate_limit import reset_all_limiters  # noqa: E402
from scripts.seed_demo_data import seed_all           # noqa: E402

ADMIN_EMAIL = "admin@demo.com"
ADMIN_PASSWORD = "Admin-Test-123"
STUDENT_EMAIL = "student@demo.com"          # Rahul Sharma (student id 1, room A-101)
STUDENT2_EMAIL = "priya@demo.com"           # Priya Patel (student id 2, room B-204)
STUDENT_PASSWORD = "Student-Test-123"

HEADERS = {"X-Requested-With": "HostelHub"}


@pytest.fixture(autouse=True)
def fresh_database():
    # runs before every test: empty database + demo data + fresh rate limits
    from app import models  # noqa: F401
    Base.metadata.drop_all(bind=engine)
    Base.metadata.create_all(bind=engine)
    install_db_objects(engine)                       # views + triggers, like the real start-up
    db = SessionLocal()
    seed_all(db)
    db.close()
    reset_all_limiters()
    # put the default limits back (some tests change them)
    settings.login_max_attempts = 5
    settings.assistant_max = 10
    settings.complaint_max = 10
    settings.llm_provider = ""
    yield


@pytest.fixture
def db():
    session = SessionLocal()
    yield session
    session.close()


def make_client():
    return TestClient(app, headers=HEADERS)


def login(client, email, password):
    return client.post("/api/auth/login", json={"email": email, "password": password})


@pytest.fixture
def anon():
    return make_client()


@pytest.fixture
def admin_client():
    client = make_client()
    assert login(client, ADMIN_EMAIL, ADMIN_PASSWORD).status_code == 200
    return client


@pytest.fixture
def student_client():
    client = make_client()
    assert login(client, STUDENT_EMAIL, STUDENT_PASSWORD).status_code == 200
    return client


@pytest.fixture
def student2_client():
    client = make_client()
    assert login(client, STUDENT2_EMAIL, STUDENT_PASSWORD).status_code == 200
    return client
