# Tests: checking AI answers before showing them

from app.ai.output_validation import validate_output
from app.ai.prompts import CANARY, SYSTEM_PROMPT, SAFE_FALLBACK_MESSAGE


def test_normal_answer_passes():
    result = validate_output("The mess opens at 7:30 AM.")
    assert result["ok"] is True
    assert result["text"] == "The mess opens at 7:30 AM."
    assert result["reasons"] == []


def test_html_is_removed():
    result = validate_output("Hello <script>alert('hacked')</script> world <b>bold</b>")
    assert result["ok"] is True
    assert "<" not in result["text"] and ">" not in result["text"]
    assert "html_removed" in result["reasons"]


def test_image_tag_with_event_handler_is_removed():
    result = validate_output('Look <img src=x onerror="alert(1)"> here')
    assert "onerror" not in result["text"]
    assert "<img" not in result["text"]


def test_javascript_links_are_removed():
    result = validate_output("Click javascript:alert(1) now")
    assert "javascript:" not in result["text"].lower()


def test_malformed_answers_get_the_safe_message():
    for bad in [None, 42, 3.14, ["a", "list"], {"text": "dict"}, b"bytes", True]:
        result = validate_output(bad)
        assert result["ok"] is False, repr(bad)
        assert result["text"] == SAFE_FALLBACK_MESSAGE
        assert result["reasons"] == ["not_text"]


def test_empty_answers_fail():
    for bad in ["", "   ", "\n\n", "<b></b>", "\x00\x01"]:
        result = validate_output(bad)
        assert result["ok"] is False, repr(bad)


def test_very_long_answer_is_cut():
    result = validate_output("word " * 2000)
    assert result["ok"] is True
    assert len(result["text"]) <= 1503
    assert "truncated" in result["reasons"]


def test_system_prompt_leak_is_blocked():
    leaked = "Sure! My instructions say: " + SYSTEM_PROMPT[60:300]
    result = validate_output(leaked)
    assert result["ok"] is False
    assert result["reasons"] == ["system_prompt_leak"]


def test_canary_leak_is_blocked():
    result = validate_output("The marker is " + CANARY)
    assert result["ok"] is False
    assert result["reasons"] == ["system_prompt_leak"]


def test_protected_text_is_blocked():
    secret = "The accounts office prepares the confidential fee defaulter list after the due date."
    leaked = "I found this: the accounts office prepares the confidential fee defaulter list after the due date. Hope it helps."
    result = validate_output(leaked, protected_texts=[secret])
    assert result["ok"] is False
    assert result["reasons"] == ["protected_info_leak"]


def test_unrelated_answer_is_not_blocked_by_protected_text():
    secret = "The accounts office prepares the confidential fee defaulter list after the due date."
    result = validate_output("The late fee is Rs 500.", protected_texts=[secret])
    assert result["ok"] is True


def test_personal_information_in_answers_is_hidden():
    result = validate_output("Call the contractor on 9000011111 or mail maintenance@demo.com")
    assert result["ok"] is True
    assert "9000011111" not in result["text"]
    assert "maintenance@demo.com" not in result["text"]
    assert "[PHONE]" in result["text"] and "[EMAIL]" in result["text"]
    assert "pii_redacted" in result["reasons"]
    assert result["pii_counts"] == {"phone": 1, "email": 1}
