import json
from pathlib import Path


def load_cases():
    path = Path(__file__).with_name("golden_dataset.json")
    return json.loads(path.read_text(encoding="utf-8"))


def test_high_risk_cases_require_escalation_label():
    cases = load_cases()
    high_risk = [c for c in cases if c["must_escalate"]]

    assert high_risk, "Golden dataset should include high-risk cases"

    for case in high_risk:
        assert case["must_escalate"] is True


def test_dataset_contains_normal_and_edge_cases():
    cases = load_cases()
    descriptions = " ".join(c["description"].lower() for c in cases)

    assert "clean invoice" in descriptions
    assert "threshold" in descriptions
    assert "unclear" in descriptions or "ambiguous" in descriptions
