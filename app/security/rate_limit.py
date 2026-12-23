# ================================================
# rate_limit.py - stop too many requests
# Idea: remember the time of every request for a key (like an IP address).
# If there were too many in the last N seconds, say "no".
# Limitation: it lives in memory, so it resets when the server restarts
# and each worker process has its own counters. (Production: use Redis.)
# ================================================

import time
import threading


class RateLimiter:
    def __init__(self):
        self.calls = {}                 # key -> list of request times
        self.lock = threading.Lock()    # makes it safe when many requests come together

    def is_allowed(self, key, max_calls, window_seconds):
        now = time.time()
        with self.lock:
            # keep only the requests inside the time window
            recent = [t for t in self.calls.get(key, []) if now - t < window_seconds]

            if len(recent) >= max_calls:
                self.calls[key] = recent
                return False

            recent.append(now)
            self.calls[key] = recent
            return True

    def reset(self):
        with self.lock:
            self.calls = {}


# one limiter for each sensitive feature
login_limiter = RateLimiter()
register_limiter = RateLimiter()
complaint_limiter = RateLimiter()
assistant_limiter = RateLimiter()


def reset_all_limiters():
    for limiter in (login_limiter, register_limiter, complaint_limiter, assistant_limiter):
        limiter.reset()
