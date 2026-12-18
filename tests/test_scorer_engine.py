import pytest
from core.scorer import VisibilityScorer, MAX_TOTAL_SCORE
from core.engine import OSINTEngine


def test_score_decay_and_cap():
    plain = VisibilityScorer.calculate_total_score([0.4, 0.4])
    decayed = VisibilityScorer.calculate_total_score([0.4, 0.4], ["a", "a"])
    assert decayed < plain
    assert VisibilityScorer.calculate_total_score([1.0] * 100) == MAX_TOTAL_SCORE


def test_engine_validation():
    with pytest.raises(ValueError):
        OSINTEngine("")
    with pytest.raises(ValueError):
        OSINTEngine("Ahmet Yılmaz").run_investigation(mode="bogus")
    with pytest.raises(ValueError):
        OSINTEngine("Ahmet Yılmaz").run_investigation(mode="smart", sub_mode="x")
