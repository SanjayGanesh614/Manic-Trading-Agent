import pytest
from benchmarks.regime import is_bearish_shift
from benchmarks.evidence import Evidence


def test_is_bearish_shift_basic():
    prev = [
        Evidence(
            evidence_id="e1",
            dimension="price",
            direction="up",
            strength=0.8,
            reliability=0.9,
            time_horizon="short",
            timestamp="2024-01-01T00:00:00Z",
            source_name="sourceA",
            url_or_tool="http://example.com/a",
            why_it_matters="price rising",
        ),
        Evidence(
            evidence_id="e2",
            dimension="momentum",
            direction="up",
            strength=0.7,
            reliability=0.85,
            time_horizon="short",
            timestamp="2024-01-01T00:00:00Z",
            source_name="sourceB",
            url_or_tool="http://example.com/b",
            why_it_matters="momentum positive",
        ),
    ]
    new = [
        Evidence(
            evidence_id="e1",
            dimension="price",
            direction="down",
            strength=0.7,
            reliability=0.9,
            time_horizon="short",
            timestamp="2024-01-02T00:00:00Z",
            source_name="sourceA",
            url_or_tool="http://example.com/a",
            why_it_matters="price falling",
        ),
        Evidence(
            evidence_id="e2",
            dimension="momentum",
            direction="up",
            strength=0.1,
            reliability=0.8,
            time_horizon="short",
            timestamp="2024-01-02T00:00:00Z",
            source_name="sourceB",
            url_or_tool="http://example.com/b",
            why_it_matters="momentum faded",
        ),
        Evidence(
            evidence_id="e3",
            dimension="volatility",
            direction="down",
            strength=0.6,
            reliability=0.8,
            time_horizon="short",
            timestamp="2024-01-02T00:00:00Z",
            source_name="sourceC",
            url_or_tool="http://example.com/c",
            why_it_matters="volatility dropping",
        ),
    ]
    assert is_bearish_shift(prev, new) is True
