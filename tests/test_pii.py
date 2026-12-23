# Tests: finding and hiding personal information

from app.security.pii import (find_pii, contains_pii, redact_pii, redact_names,
                              add_custom_rule, clear_custom_rules)


def test_phone_numbers_in_different_formats():
    text = "Call 9876543210 or +91 98765 43210 or 098765-43210 or 919876543210"
    result, counts = redact_pii(text)
    assert result == "Call [PHONE] or [PHONE] or [PHONE] or [PHONE]"
    assert counts == {"phone": 4}


def test_email_addresses():
    result, counts = redact_pii("Write to rahul.sharma+hostel@demo.com or admin@college.edu.in")
    assert result == "Write to [EMAIL] or [EMAIL]"
    assert counts == {"email": 2}


def test_student_ids():
    result, counts = redact_pii("My id is S001 and my friend is s0234")
    assert result == "My id is [STUDENT_ID] and my friend is [STUDENT_ID]"
    assert counts == {"student_id": 2}


def test_id_numbers():
    result, counts = redact_pii("ID 2345 6789 0123 is mine")
    assert result == "ID [ID_NUMBER] is mine"
    assert counts == {"id_number": 1}


def test_before_and_after_example():
    before = "Hi, I am S004. My number is 9876543213 and my email is sneha@demo.com. Please fix the WiFi in room C-301."
    after, counts = redact_pii(before)
    print("\nBEFORE:", before, "\nAFTER :", after)
    assert after == "Hi, I am [STUDENT_ID]. My number is [PHONE] and my email is [EMAIL]. Please fix the WiFi in room C-301."
    assert sum(counts.values()) == 3


def test_normal_text_is_not_changed():
    normal = [
        "What is for dinner today?",
        "Room A-101 is on the 1st floor",
        "The fee is Rs 500 after July 25, 2025",
        "Mess timings: breakfast 7:30 to 9:00 AM",
        "Block B has 24 rooms and 120 beds",
        "Raise complaint CMP001 about the fan",
    ]
    for text in normal:
        result, counts = redact_pii(text)
        assert result == text, text
        assert counts == {}


def test_find_pii_gives_positions():
    found = find_pii("call 9876543210 now")
    assert found == [{"type": "phone", "start": 5, "end": 15}]
    assert contains_pii("mail me at a@b.com") is True
    assert contains_pii("nothing private here") is False


def test_redacting_twice_changes_nothing():
    once, _ = redact_pii("my number is 9876543210")
    twice, counts = redact_pii(once)
    assert once == twice
    assert counts == {}


def test_custom_rule_for_other_personal_information():
    add_custom_rule("roll_number", r"\b2\d{2}[A-Z]{3}\d{3}\b", "[ROLL_NO]")
    try:
        result, counts = redact_pii("My roll number is 231CSE045")
        assert result == "My roll number is [ROLL_NO]"
        assert counts == {"roll_number": 1}
    finally:
        clear_custom_rules()
    assert redact_pii("My roll number is 231CSE045")[0] == "My roll number is 231CSE045"


def test_known_names_are_hidden():
    names = ["Rahul Sharma", "Priya Patel"]
    result, count = redact_names("Is rahul sharma in the same block as Priya Patel?", names)
    assert result == "Is [NAME] in the same block as [NAME]?"
    assert count == 2


def test_empty_and_none():
    assert redact_pii("") == ("", {})
    assert redact_pii(None) == ("", {})
