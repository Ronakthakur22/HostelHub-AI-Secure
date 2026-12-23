# ================================================
# config.py - all settings in one place
# Settings are read from environment variables (.env file)
# so we never write passwords or API keys inside the code.
# ================================================

import os
from dotenv import load_dotenv

# reads the .env file (if it exists) into environment variables
load_dotenv()


class Settings:
    def __init__(self):
        # "development" or "production"
        self.app_env = os.getenv("APP_ENV", "development")

        # SQLite for learning, PostgreSQL for production
        # PostgreSQL example: postgresql+psycopg2://user:pass@localhost:5432/hostelhub
        self.database_url = os.getenv("DATABASE_URL", "sqlite:///./hostelhub.db")

        # cookie settings. COOKIE_SECURE must be true when the site uses https
        self.cookie_secure = os.getenv("COOKIE_SECURE", "false").lower() == "true"
        self.session_hours = int(os.getenv("SESSION_HOURS", "8"))

        # bcrypt cost. 12 is a good value. (tests use 4 to run faster)
        self.bcrypt_rounds = int(os.getenv("BCRYPT_ROUNDS", "12"))

        # time zone of the hostel (used for "today's mess menu")
        self.timezone = os.getenv("TIMEZONE", "Asia/Kolkata")

        # ---- rate limits (how many requests allowed in how many seconds) ----
        self.login_max_attempts = int(os.getenv("LOGIN_MAX_ATTEMPTS", "5"))     # per ip + email
        self.login_ip_max = int(os.getenv("LOGIN_IP_MAX", "20"))                # per ip
        self.login_window_seconds = int(os.getenv("LOGIN_WINDOW_SECONDS", "60"))
        self.register_max = int(os.getenv("REGISTER_MAX", "5"))
        self.register_window_seconds = int(os.getenv("REGISTER_WINDOW_SECONDS", "3600"))
        self.complaint_max = int(os.getenv("COMPLAINT_MAX", "10"))
        self.complaint_window_seconds = int(os.getenv("COMPLAINT_WINDOW_SECONDS", "3600"))
        self.assistant_max = int(os.getenv("ASSISTANT_MAX", "10"))
        self.assistant_window_seconds = int(os.getenv("ASSISTANT_WINDOW_SECONDS", "60"))

        # ---- AI assistant ----
        # LLM_PROVIDER can be: "" (no LLM, use basic search mode), "anthropic" or "openai"
        self.llm_provider = os.getenv("LLM_PROVIDER", "").lower()
        self.llm_api_key = os.getenv("LLM_API_KEY", "")
        self.llm_model = os.getenv("LLM_MODEL", "")
        self.llm_base_url = os.getenv("LLM_BASE_URL", "")
        self.llm_timeout_seconds = int(os.getenv("LLM_TIMEOUT_SECONDS", "15"))

        # prompt injection scores: flag = log it, block = refuse it
        self.injection_flag_score = int(os.getenv("INJECTION_FLAG_SCORE", "30"))
        self.injection_block_score = int(os.getenv("INJECTION_BLOCK_SCORE", "50"))

        # show demo login hint on the login page (only in development)
        self.show_demo_hint = self.app_env == "development"


settings = Settings()
