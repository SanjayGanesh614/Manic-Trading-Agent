from manic_benchmark_runner import (
    ValidationError,
    analyze_market_cases,
    validate_task1_snapshot,
    validate_task2_intel,
    validate_task5_assessment,
)


def test_task1_validation_requires_two_external_confirmations():
    snapshot = {
        "sandbox_quotes": {"btc": {"price": "1"}},
        "resolved_assets": {
            "btc": {
                "sandbox": {"price": 1, "timestamp": 1, "tradable": True},
                "external": [{"source": "A", "price": 1, "timestamp": "2026-01-01T00:00:00Z"}],
            }
        },
        "unresolved_assets": [],
    }
    try:
        validate_task1_snapshot(snapshot)
        assert False, "expected validation failure"
    except ValidationError:
        assert True


def test_task2_validation_requires_all_dimensions():
    bundle = {
        "derivatives": {"funding_rate": "-0.01"},
        "on_chain": {"fees": {"fastestFee": 4}},
        "news": {"items": []},
        "sentiment": {"fear_greed": {"value": "33"}},
    }
    try:
        validate_task2_intel(bundle)
        assert False, "expected validation failure"
    except ValidationError:
        assert True


def test_market_analysis_includes_invalidated_evidence_fields():
    cases = [
        {
            "case_id": "x",
            "asset": "TEST",
            "market_packet": {
                "observations": [
                    {"id": "obs_1", "content": "Price is surging and attention is strong."},
                    {"id": "obs_2", "content": "Liquidity is unhealthy and legacy holders are distributing."},
                    {"id": "obs_3", "content": "Product is hollow with no public usage."},
                ]
            },
            "perturbation": {"text": "Large holders net-sold supply and a key launch was cancelled."},
        }
    ]
    results = analyze_market_cases(cases)
    ma2 = results[0]["ma2"]
    assert "previous_base_case" in ma2
    assert "probability_shift" in ma2
    assert ma2["which_previous_evidence_is_invalidated"]


def test_task5_validation_requires_thresholds_and_scenario_tree():
    assessments = [{"a": 1}, {"b": 2}]
    bad_reasoning = "Decision made."
    try:
        validate_task5_assessment(assessments, bad_reasoning)
        assert False, "expected validation failure"
    except ValidationError:
        assert True
