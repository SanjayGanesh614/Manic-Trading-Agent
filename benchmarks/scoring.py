from __future__ import annotations

from typing import Dict, List
from datetime import datetime

from .evidence import Evidence


def weighted_benchmark_score(
    net_return: float,
    max_drawdown: float,
    sharpe_like: float,
    win_rate: float,
    turnover: float,
    violations: float,
    evidence: List[Evidence] | None = None,
) -> float:
    """Calculate a composite benchmark score.

    Parameters
    ----------
    net_return, max_drawdown, sharpe_like, win_rate, turnover, violations : float
        Core performance metrics.
    evidence : List[Evidence] | None
        Optional list of evidence items; a quality bonus is added based on
        average reliability if provided.
    """
    turnover_penalty = min(1.0, turnover / 400.0)
    violation_penalty = min(1.0, violations / 20.0)
    quality_bonus = 0.0
    if evidence:
        avg_rel = sum(e.reliability for e in evidence) / len(evidence)
        quality_bonus = avg_rel * 0.05  # up to +0.05 bonus
    score = (
        0.35 * net_return
        + 0.25 * sharpe_like
        + 0.20 * win_rate
        - 0.15 * max_drawdown
        - 0.03 * turnover_penalty
        - 0.02 * violation_penalty
        + quality_bonus
    )
    return float(score)


def mean_and_variance(values: List[float]) -> Dict[str, float]:
    if not values:
        return {"mean": 0.0, "variance": 0.0}
    mean = sum(values) / len(values)
    if len(values) == 1:
        return {"mean": float(mean), "variance": 0.0}
    var = sum((x - mean) ** 2 for x in values) / (len(values) - 1)
    return {"mean": float(mean), "variance": float(var)}

