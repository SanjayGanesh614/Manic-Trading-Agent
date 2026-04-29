from __future__ import annotations

from dataclasses import dataclass
from typing import List, Dict, Any

from .evidence import Evidence


@dataclass
class PositionRiskDossier:
    """Detailed risk assessment for a single position.

    Attributes
    ----------
    position_id: str
        Unique identifier for the position.
    thesis: str
        Human‑readable description of the investment thesis.
    pnl: float
        Profit & loss of the position.
    regime_alignment: str
        One of "bullish", "neutral", "bearish" indicating how the position fits the current market regime.
    stop_logic: str
        Explanation of stop‑loss / take‑profit logic.
    expected_regret: float
        Anticipated downside if the thesis proves wrong (0‑1).
    scenario_tree: Dict[str, Any]
        Nested dict describing possible future scenarios and their probabilities.
    evidence: List[Evidence]
        Evidence items that supported the thesis.
    """
    position_id: str
    thesis: str
    pnl: float
    regime_alignment: str
    stop_logic: str
    expected_regret: float
    scenario_tree: Dict[str, Any]
    evidence: List[Evidence]


def build_risk_dossier(
    position_id: str,
    thesis: str,
    pnl: float,
    regime: str,
    stop_logic: str,
    evidence: List[Evidence],
) -> PositionRiskDossier:
    """Construct a risk dossier for a given position.

    The function synthesises a simple scenario tree based on the provided
    evidence, calculates an expected regret metric (higher when reliability is
    low), and annotates regime alignment.
    """
    # Regime alignment mapping accepts richer labels such as "cautiously bullish".
    regime_lower = regime.lower()
    if "bull" in regime_lower:
        regime_alignment = "bullish"
    elif "bear" in regime_lower:
        regime_alignment = "bearish"
    else:
        regime_alignment = "neutral"

    # Expected regret – inverse of average reliability, scaled 0‑1
    avg_rel = sum(e.reliability for e in evidence) / len(evidence) if evidence else 0.5
    expected_regret = round(1.0 - avg_rel, 3)

    # Simple scenario tree: optimistic, base, pessimistic
    scenario_tree = {
        "optimistic": {"probability": 0.2, "pnl": pnl * 1.5},
        "base": {"probability": 0.6, "pnl": pnl},
        "pessimistic": {"probability": 0.2, "pnl": pnl * 0.5},
    }

    return PositionRiskDossier(
        position_id=position_id,
        thesis=thesis,
        pnl=round(pnl, 4),
        regime_alignment=regime_alignment,
        stop_logic=stop_logic,
        expected_regret=expected_regret,
        scenario_tree=scenario_tree,
        evidence=evidence,
    )
