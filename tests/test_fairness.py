from src.matcher.fairness.evaluation import evaluate_fairness


def test_equal_selection_rates_pass():
    records = (
        [{"group": "A", "score": 90}] * 8
        + [{"group": "A", "score": 40}] * 2
        + [{"group": "B", "score": 90}] * 8
        + [{"group": "B", "score": 40}] * 2
    )

    result = evaluate_fairness(records, 70)

    assert result["selection_rates"] == {"A": 0.8, "B": 0.8}
    assert result["impact_ratio"] == 1.0
    assert result["passes_four_fifths"] is True


def test_four_fifths_boundary_passes():
    records = (
        [{"group": "A", "score": 90}] * 8
        + [{"group": "A", "score": 40}] * 2
        + [{"group": "B", "score": 90}] * 10
    )

    result = evaluate_fairness(records, 70)

    assert result["impact_ratio"] == 0.8
    assert result["passes_four_fifths"] is True
def test_four_fifths_boundary_fails():
    records = (
        [{"group": "A", "score": 70}] * 79
        + [{"group": "A", "score": 40}] * 21
        + [{"group": "B", "score": 70}] * 100
    )

    result = evaluate_fairness(records, 70)

    assert result["impact_ratio"] == 0.79
    assert result["passes_four_fifths"] is False


def test_empty_records_return_neutral_result():
    result = evaluate_fairness([], 70)

    assert result["total_records"] == 0
    assert result["selection_rates"] == {}
    assert result["impact_ratio"] == 1.0
    assert result["passes_four_fifths"] is True
def test_zero_selection_rates_return_neutral_ratio():
    records = [
        {"group": "A", "score": 40},
        {"group": "A", "score": 50},
        {"group": "B", "score": 30},
        {"group": "B", "score": 60},
    ]

    result = evaluate_fairness(records, 70)

    assert result["selection_rates"] == {"A": 0.0, "B": 0.0}
    assert result["impact_ratio"] == 1.0
    assert result["passes_four_fifths"] is True
import pytest


def test_rejects_non_list_records():
    with pytest.raises(TypeError, match="Records must be a list"):
        evaluate_fairness("invalid", 70)


def test_rejects_invalid_threshold():
    with pytest.raises(ValueError, match="Threshold must be between 0 and 100"):
        evaluate_fairness([], 120)
def test_synthetic_audit_cohort_passes_fairness_gate():
    records = (
        [{"group": "Group A", "score": 85}] * 80
        + [{"group": "Group A", "score": 40}] * 20
        + [{"group": "Group B", "score": 85}] * 75
        + [{"group": "Group B", "score": 40}] * 25
    )

    result = evaluate_fairness(records, 70)

    assert result["passes_four_fifths"] is True
    assert result["impact_ratio"] == 0.938
