# ================================================
# llm_client.py - talks to an external AI provider (optional)
# Everything comes from environment variables (.env):
#   LLM_PROVIDER = anthropic | openai
#   LLM_API_KEY, LLM_MODEL, LLM_BASE_URL (optional)
# If nothing is set, or the provider is down, we raise LLMUnavailable
# and the assistant falls back to its basic search mode.
# ================================================

import httpx

from app.config import settings


class LLMUnavailable(Exception):
    pass


def is_llm_configured():
    return bool(settings.llm_provider in ("anthropic", "openai")
                and settings.llm_api_key and settings.llm_model)


# ---------- building requests ----------

def build_anthropic_request(system_prompt, user_message):
    base = settings.llm_base_url or "https://api.anthropic.com"
    url = base.rstrip("/") + "/v1/messages"
    headers = {
        "x-api-key": settings.llm_api_key,
        "anthropic-version": "2023-06-01",
        "content-type": "application/json",
    }
    body = {
        "model": settings.llm_model,
        "max_tokens": 400,                      # limits cost and answer length
        "system": system_prompt,
        "messages": [{"role": "user", "content": user_message}],
    }
    return url, headers, body


def build_openai_request(system_prompt, user_message):
    base = settings.llm_base_url or "https://api.openai.com/v1"
    url = base.rstrip("/") + "/chat/completions"
    headers = {
        "Authorization": "Bearer " + settings.llm_api_key,
        "content-type": "application/json",
    }
    body = {
        "model": settings.llm_model,
        "max_tokens": 400,
        "messages": [
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": user_message},
        ],
    }
    return url, headers, body


# ---------- reading responses (raise ValueError if the shape is wrong) ----------

def parse_anthropic_response(data):
    blocks = data["content"]
    texts = [b["text"] for b in blocks if isinstance(b, dict) and b.get("type") == "text"]
    if not texts:
        raise ValueError("no text in response")
    return "".join(texts)


def parse_openai_response(data):
    text = data["choices"][0]["message"]["content"]
    if not isinstance(text, str):
        raise ValueError("content is not text")
    return text


def ask_llm(system_prompt, user_message):
    if not is_llm_configured():
        raise LLMUnavailable("LLM is not configured")

    if settings.llm_provider == "anthropic":
        url, headers, body = build_anthropic_request(system_prompt, user_message)
        parser = parse_anthropic_response
    else:
        url, headers, body = build_openai_request(system_prompt, user_message)
        parser = parse_openai_response

    try:
        response = httpx.post(url, headers=headers, json=body,
                              timeout=settings.llm_timeout_seconds)
    except httpx.HTTPError:
        raise LLMUnavailable("could not reach the AI provider")

    if response.status_code != 200:
        raise LLMUnavailable("AI provider returned status " + str(response.status_code))

    try:
        return parser(response.json())
    except (ValueError, KeyError, IndexError, TypeError):
        raise LLMUnavailable("AI provider sent an unexpected response")
