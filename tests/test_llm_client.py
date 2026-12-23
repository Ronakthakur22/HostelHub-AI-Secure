# Tests: talking to the AI provider (no real internet calls: httpx.post is replaced)

import httpx
import pytest

from app.ai import llm_client
from app.ai.llm_client import (LLMUnavailable, ask_llm, parse_anthropic_response, parse_openai_response,
                               build_anthropic_request, build_openai_request, is_llm_configured)
from app.config import settings


class FakeResponse:
    def __init__(self, status_code=200, data=None, bad_json=False):
        self.status_code = status_code
        self._data = data
        self._bad_json = bad_json

    def json(self):
        if self._bad_json:
            raise ValueError("not json")
        return self._data


@pytest.fixture
def configured(monkeypatch):
    monkeypatch.setattr(settings, "llm_provider", "anthropic")
    monkeypatch.setattr(settings, "llm_api_key", "test-key-not-real")
    monkeypatch.setattr(settings, "llm_model", "some-model")
    monkeypatch.setattr(settings, "llm_base_url", "")


def test_not_configured_raises():
    assert is_llm_configured() is False
    with pytest.raises(LLMUnavailable):
        ask_llm("system", "hello")


def test_parse_anthropic_response():
    data = {"content": [{"type": "text", "text": "Hello "}, {"type": "text", "text": "world"}]}
    assert parse_anthropic_response(data) == "Hello world"
    with pytest.raises(ValueError):
        parse_anthropic_response({"content": []})
    with pytest.raises(KeyError):
        parse_anthropic_response({"nope": 1})


def test_parse_openai_response():
    data = {"choices": [{"message": {"content": "Hi there"}}]}
    assert parse_openai_response(data) == "Hi there"
    with pytest.raises(ValueError):
        parse_openai_response({"choices": [{"message": {"content": None}}]})
    with pytest.raises(IndexError):
        parse_openai_response({"choices": []})


def test_request_shapes(configured):
    url, headers, body = build_anthropic_request("SYS", "USER")
    assert url == "https://api.anthropic.com/v1/messages"
    assert headers["x-api-key"] == "test-key-not-real"
    assert body["system"] == "SYS" and body["messages"][0]["content"] == "USER"
    assert body["max_tokens"] <= 500

    url, headers, body = build_openai_request("SYS", "USER")
    assert url.endswith("/chat/completions")
    assert headers["Authorization"] == "Bearer test-key-not-real"
    assert body["messages"][0] == {"role": "system", "content": "SYS"}


def test_successful_call(configured, monkeypatch):
    sent = {}

    def fake_post(url, headers=None, json=None, timeout=None):
        sent["url"] = url
        sent["timeout"] = timeout
        return FakeResponse(200, {"content": [{"type": "text", "text": "answer"}]})

    monkeypatch.setattr(llm_client.httpx, "post", fake_post)
    assert ask_llm("system", "hello") == "answer"
    assert sent["timeout"] == settings.llm_timeout_seconds


def test_openai_style_call(configured, monkeypatch):
    monkeypatch.setattr(settings, "llm_provider", "openai")
    monkeypatch.setattr(llm_client.httpx, "post", lambda *a, **k: FakeResponse(
        200, {"choices": [{"message": {"content": "answer 2"}}]}))
    assert ask_llm("system", "hello") == "answer 2"


@pytest.mark.parametrize("response", [
    FakeResponse(500, {}),
    FakeResponse(429, {}),
    FakeResponse(200, bad_json=True),
    FakeResponse(200, {"unexpected": "shape"}),
    FakeResponse(200, {"content": "not a list"}),
])
def test_provider_problems_become_llm_unavailable(configured, monkeypatch, response):
    monkeypatch.setattr(llm_client.httpx, "post", lambda *a, **k: response)
    with pytest.raises(LLMUnavailable):
        ask_llm("system", "hello")


def test_network_errors_become_llm_unavailable(configured, monkeypatch):
    def broken(*args, **kwargs):
        raise httpx.ConnectTimeout("timed out")

    monkeypatch.setattr(llm_client.httpx, "post", broken)
    with pytest.raises(LLMUnavailable):
        ask_llm("system", "hello")


def test_api_key_is_never_in_the_assistant_response(student_client, configured, monkeypatch):
    monkeypatch.setattr(llm_client.httpx, "post", lambda *a, **k: FakeResponse(500, {}))
    data = student_client.post("/api/assistant/ask", json={"question": "What is the guest policy?"}).json()
    assert "test-key-not-real" not in str(data)
    assert data["mode"] == "retrieval_only"
