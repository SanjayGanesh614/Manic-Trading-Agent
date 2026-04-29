import pytest
from benchmarks.validation import validate_regime_output
from benchmarks.evidence import Evidence

def test_validate_regime_output_valid():
    prev = [
        Evidence("e1", "price", "up", 0.8, 0.9, "short", "t1", "s1", "u1", "m1"),
        Evidence("e2", "momentum", "up", 0.7, 0.8, "short", "t1", "s1", "u1", "m1")
    ]
    new = [
        Evidence("e1", "price", "down", 0.2, 0.9, "t2", "s1", "u1", "m1", "r1"),
        Evidence("e3", "volatility", "down", 0.7, 0.8, "t2", "s1", "u1", "m1", "r1")
    ]
    # e1 was 0.8, now 0.2 (< 0.3) -> Invalidated
    # e3 has reliability 0.8 (>= 0.7) -> Counter
    assert validate_regime_output(prev, new, "e1", "e3") is True

def test_validate_regime_output_not_invalidated():
    prev = [Evidence("e1", "price", "up", 0.8, 0.9, "t1", "s1", "u1", "m1", "r1")]
    new = [Evidence("e1", "price", "down", 0.4, 0.9, "t2", "s1", "u1", "m1", "r1")]
    # e1 is 0.4 which is >= 0.3
    with pytest.raises(ValueError, match="not sufficiently weakened"):
        validate_regime_output(prev, new, "e1", "e1")

def test_validate_regime_output_low_reliability_counter():
    prev = [Evidence("e1", "price", "up", 0.8, 0.9, "t1", "s1", "u1", "m1", "r1")]
    new = [
        Evidence("e1", "price", "down", 0.1, 0.9, "t2", "s1", "u1", "m1", "r1"),
        Evidence("e3", "volatility", "down", 0.7, 0.5, "t2", "s1", "u1", "m1", "r1")
    ]
    # e3 has reliability 0.5 (< 0.7)
    with pytest.raises(ValueError, match="does not meet reliability threshold"):
        validate_regime_output(prev, new, "e1", "e3")
