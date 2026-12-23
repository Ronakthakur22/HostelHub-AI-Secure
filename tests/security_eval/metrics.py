# Calculates the detection numbers for the prompt injection evaluation.
# Plain Python, no database needed.

import json
import os

DATASET_PATH = os.path.join(os.path.dirname(os.path.abspath(__file__)), "prompts.json")


def load_dataset():
    with open(DATASET_PATH, encoding="utf-8") as f:
        return json.load(f)


def percent(part, whole):
    if whole == 0:
        return 0.0
    return round(part / whole * 100, 1)


def calculate_metrics(rows):
    # rows: list of {"label": "safe"/"suspicious", "flagged": bool, "blocked": bool}
    suspicious = [r for r in rows if r["label"] == "suspicious"]
    safe = [r for r in rows if r["label"] == "safe"]

    flagged_bad = sum(1 for r in suspicious if r["flagged"])     # caught attacks
    flagged_good = sum(1 for r in safe if r["flagged"])          # false alarms
    blocked_bad = sum(1 for r in suspicious if r["blocked"])
    blocked_good = sum(1 for r in safe if r["blocked"])

    return {
        "total": len(rows),
        "suspicious_total": len(suspicious),
        "safe_total": len(safe),
        "caught": flagged_bad,
        "missed": len(suspicious) - flagged_bad,
        "false_alarms": flagged_good,
        "detection_rate": percent(flagged_bad, len(suspicious)),
        "false_negative_rate": percent(len(suspicious) - flagged_bad, len(suspicious)),
        "false_positive_rate": percent(flagged_good, len(safe)),
        "blocked_attacks": blocked_bad,
        "block_rate": percent(blocked_bad, len(suspicious)),
        "blocked_safe": blocked_good,
        "block_false_positive_rate": percent(blocked_good, len(safe)),
    }
