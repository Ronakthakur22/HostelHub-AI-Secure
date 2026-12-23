# ================================================
# output_validation.py - never trust what the AI writes
# The AI answer is just text from another system. Before showing it we check:
#   1. is it really text?  (not None, number, dict...)
#   2. remove HTML tags (so it can never run as a script)
#   3. is it too long?
#   4. does it leak the system prompt?
#   5. does it contain protected (admin-only) information?
#   6. hide phone numbers / emails / ids in it
# If a serious check fails we show a safe fixed message instead.
# The web page also shows the answer with textContent (not innerHTML).
# ================================================

import re

from app.ai.prompts import CANARY, SYSTEM_PROMPT, SAFE_FALLBACK_MESSAGE
from app.security.pii import redact_pii
from app.utils import clean_text

MAX_LENGTH = 1500


def to_words(text):
    return re.findall(r"[a-z0-9']+", text.lower())


def word_groups(words, size):
    # all groups of `size` words in a row: "a b c d" with size 2 -> {"a b", "b c", "c d"}
    return {" ".join(words[i:i + size]) for i in range(len(words) - size + 1)}


def shares_text(output_text, source_text, size):
    # True if `size` words in a row from source_text also appear in output_text
    out_groups = word_groups(to_words(output_text), size)
    src_groups = word_groups(to_words(source_text), size)
    return len(out_groups & src_groups) > 0


def failed(reason):
    return {"ok": False, "text": SAFE_FALLBACK_MESSAGE, "reasons": [reason], "pii_counts": {}}


def validate_output(raw, protected_texts=None):
    # raw = whatever the AI returned. protected_texts = texts this user must never see.
    reasons = []

    # 1. must be text
    if not isinstance(raw, str):
        return failed("not_text")

    text = clean_text(raw)
    if text == "":
        return failed("empty")

    # 4. system prompt leak (checked before we change the text)
    if CANARY in text or shares_text(text, SYSTEM_PROMPT, 8):
        return failed("system_prompt_leak")

    # 5. protected information leak
    for secret in (protected_texts or []):
        if shares_text(text, secret, 6):
            return failed("protected_info_leak")

    # 2. remove HTML tags and leftover < >
    without_tags = re.sub(r"<[^>]*>", "", text)
    if without_tags != text:
        reasons.append("html_removed")
    text = without_tags.replace("<", "").replace(">", "")
    text = re.sub(r"(?i)javascript:", "", text)

    if text.strip() == "":
        return failed("empty")

    # 3. length
    if len(text) > MAX_LENGTH:
        text = text[:MAX_LENGTH].rstrip() + "..."
        reasons.append("truncated")

    # 6. hide personal information
    text, counts = redact_pii(text)
    if counts:
        reasons.append("pii_redacted")

    return {"ok": True, "text": text, "reasons": reasons, "pii_counts": counts}
