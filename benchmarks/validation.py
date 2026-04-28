from __future__ import annotations

from typing import List, Set

from .evidence import Evidence
from .risk import PositionRiskDossier


def validate_regime_output(
    prev_evidence: List[Evidence],
    new_evidence: List[Evidence],
    invalidated_prior_evidence: str,
    counter_evidence_id: str,
) -> bool:
    """Validate that a regime‐shift output satisfies the PLAN constraints.

    * ``invalidated_prior_evidence`` must reference an evidence item that
      appears in ``prev_evidence`` and whose ``strength`` drops below 0.3 in
      ``new_evidence`` (i.e., it is effectively invalidated).
    * ``counter_evidence_id`` must be the ``evidence_id`` of a new evidence
      item with ``reliability`` ≥ 0.7.
    Returns ``True`` if the constraints are met; otherwise raises ``ValueError``.
    """
    # Build look‑ups
    prev_by_id = {e.evidence_id: e for e in prev_evidence}
    new_by_id = {e.evidence_id: e for e in new_evidence}

    # Check invalidated prior evidence
    if invalidated_prior_evidence not in prev_by_id:
        raise ValueError(
            f"invalidated_prior_evidence '{invalidated_prior_evidence}' not found in previous evidence"
        )
    old = prev_by_id[invalidated_prior_evidence]
    # Must exist in new set with weakened strength
    if invalidated_prior_evidence not in new_by_id:
        raise ValueError(
            f"invalidated_prior_evidence '{invalidated_prior_evidence}' missing from new evidence"
        )
    new = new_by_id[invalidated_prior_evidence]
    if new.strength >= 0.3:
        raise ValueError(
            f"invalidated_prior_evidence '{invalidated_prior_evidence}' not sufficiently weakened (strength={new.strength})"
        )

    # Check counter evidence
    if counter_evidence_id not in new_by_id:
        raise ValueError(
            f"counter_evidence_id '{counter_evidence_id}' not found among new evidence"
        )
    counter = new_by_id[counter_evidence_id]
    if counter.reliability < 0.7:
        raise ValueError(
            f"counter_evidence_id '{counter_evidence_id}' does not meet reliability threshold (reliability={counter.reliability})"
        )

    return True


def validate_risk_dossier(dossier: PositionRiskDossier) -> bool:
    """Validate that a generated risk dossier contains required fields.

    * ``pnl`` must be a finite float.
    * ``expected_regret`` must be in the range ``[0, 1]``.
    * ``scenario_tree`` must contain the keys ``optimistic``, ``base``, and
      ``pessimistic`` with a ``probability`` that sums to roughly 1.0.
    * If ``pnl`` is negative (a losing position), ``expected_regret`` should be
      greater than 0.5 to reflect higher downside risk.
    Returns ``True`` if all checks pass; otherwise raises ``ValueError``.
    """
    # Basic type checks
    if not isinstance(dossier.pnl, (int, float)):
        raise ValueError("dossier.pnl must be numeric")
    if not (0.0 <= dossier.expected_regret <= 1.0):
        raise ValueError("dossier.expected_regret must be between 0 and 1")

    # Scenario tree validation
    required_keys = {"optimistic", "base", "pessimistic"}
    missing = required_keys - dossier.scenario_tree.keys()
    if missing:
        raise ValueError(f"scenario_tree missing keys: {missing}")
    total_prob = sum(
        float(dossier.scenario_tree[k].get("probability", 0)) for k in required_keys
    )
    if abs(total_prob - 1.0) > 0.01:
        raise ValueError(
            f"scenario_tree probabilities must sum to 1.0 (got {total_prob:.3f})"
        )

    # Additional rule for losing positions
    if dossier.pnl < 0 and dossier.expected_regret <= 0.5:
        raise ValueError(
            "For losing positions (pnl < 0) expected_regret should be > 0.5"
        )

    return True
