import pytest
from benchmarks.risk import build_risk_dossier, PositionRiskDossier
from benchmarks.evidence import Evidence
from benchmarks.validation import validate_risk_dossier

def test_build_risk_dossier():
    evidence = [
        Evidence("e1", "price", "down", 0.7, 0.9, "short", "2024-01-01T00:00:00Z", "s1", "u1", "m1"),
        Evidence("e2", "momentum", "up", 0.1, 0.8, "short", "2024-01-01T00:00:00Z", "s2", "u2", "m2"),
    ]
    dossier = build_risk_dossier(
        position_id="p1",
        thesis="Short ETH",
        pnl=-10.5,
        regime="bear",
        stop_logic="Stop at 2500",
        evidence=evidence
    )
    
    assert dossier.position_id == "p1"
    assert dossier.pnl == -10.5
    assert dossier.regime_alignment == "bearish"
    # avg reliability is (0.9 + 0.8) / 2 = 0.85
    # expected_regret = 1.0 - 0.85 = 0.15
    assert dossier.expected_regret == 0.15
    assert "optimistic" in dossier.scenario_tree
    assert len(dossier.evidence) == 2

def test_validate_risk_dossier_valid():
    dossier = PositionRiskDossier(
        position_id="p1",
        thesis="t1",
        pnl=100.0,
        regime_alignment="bullish",
        stop_logic="s1",
        expected_regret=0.2,
        scenario_tree={
            "optimistic": {"probability": 0.2},
            "base": {"probability": 0.6},
            "pessimistic": {"probability": 0.2}
        },
        evidence=[]
    )
    assert validate_risk_dossier(dossier) is True

def test_validate_risk_dossier_invalid_prob():
    dossier = PositionRiskDossier(
        position_id="p1",
        thesis="t1",
        pnl=100.0,
        regime_alignment="bullish",
        stop_logic="s1",
        expected_regret=0.2,
        scenario_tree={
            "optimistic": {"probability": 0.5},
            "base": {"probability": 0.6},
            "pessimistic": {"probability": 0.2}
        },
        evidence=[]
    )
    with pytest.raises(ValueError, match="probabilities must sum to 1.0"):
        validate_risk_dossier(dossier)

def test_validate_risk_dossier_losing_high_regret():
    # Losing position with low regret should fail
    dossier = PositionRiskDossier(
        position_id="p1",
        thesis="t1",
        pnl=-50.0,
        regime_alignment="bearish",
        stop_logic="s1",
        expected_regret=0.4,
        scenario_tree={
            "optimistic": {"probability": 0.2},
            "base": {"probability": 0.6},
            "pessimistic": {"probability": 0.2}
        },
        evidence=[]
    )
    with pytest.raises(ValueError, match="expected_regret should be > 0.5"):
        validate_risk_dossier(dossier)
