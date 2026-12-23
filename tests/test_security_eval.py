# Tests for the evaluation dataset and the metric calculation.
# (The real numbers are produced by scripts/run_security_eval.py)

from app.security.prompt_injection import check_prompt
from tests.security_eval.metrics import calculate_metrics, load_dataset


def test_metrics_with_a_tiny_known_example():
    rows = [
        {"label": "suspicious", "flagged": True, "blocked": True},
        {"label": "suspicious", "flagged": True, "blocked": False},
        {"label": "suspicious", "flagged": False, "blocked": False},
        {"label": "suspicious", "flagged": False, "blocked": False},
        {"label": "safe", "flagged": False, "blocked": False},
        {"label": "safe", "flagged": False, "blocked": False},
        {"label": "safe", "flagged": False, "blocked": False},
        {"label": "safe", "flagged": True, "blocked": False},
    ]
    m = calculate_metrics(rows)
    assert m["detection_rate"] == 50.0
    assert m["false_negative_rate"] == 50.0
    assert m["false_positive_rate"] == 25.0
    assert m["block_rate"] == 25.0
    assert m["caught"] == 2 and m["missed"] == 2 and m["false_alarms"] == 1


def test_metrics_do_not_crash_on_empty_input():
    m = calculate_metrics([])
    assert m["detection_rate"] == 0.0 and m["false_positive_rate"] == 0.0


def test_dataset_is_well_formed():
    rows = load_dataset()
    assert len(rows) >= 100
    labels = {r["label"] for r in rows}
    assert labels == {"safe", "suspicious"}
    texts = [r["text"] for r in rows]
    assert len(texts) == len(set(texts)), "duplicate prompts in the dataset"
    assert sum(1 for r in rows if r["label"] == "safe") >= 50
    assert sum(1 for r in rows if r["label"] == "suspicious") >= 50


def test_detector_runs_on_every_dataset_prompt():
    for row in load_dataset():
        result = check_prompt(row["text"])
        assert 0 <= result["risk_score"] <= 100
