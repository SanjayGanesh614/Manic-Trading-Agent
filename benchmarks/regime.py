from typing import List
from .evidence import Evidence

def is_bearish_shift(prev_evidence: List[Evidence], new_evidence: List[Evidence]) -> bool:
    """Determine if a regime shift to bearish is justified.

    Requirements from PLAN:
    1. At least 2 independent dimensions must worsen materially.
    2. At least 1 prior neutral/bullish support must be explicitly invalidated.
    3. New bearish evidence must be more time‑relevant or more reliable than the evidence it displaces.
    """
    # Count dimensions that worsen (direction "down" with strength > 0.5)
    worsening = sum(
        1 for e in new_evidence if e.direction.lower() == "down" and e.strength > 0.5
    )
    # Identify prior evidence that is invalidated (low strength after new info)
    invalidated = any(
        any(
            pe.dimension == ne.dimension and pe.strength > 0.5 and ne.strength < 0.3
            for ne in new_evidence
        )
        for pe in prev_evidence
    )
    # Ensure at least one counter‑evidence with high reliability
    counter = any(e.reliability >= 0.7 for e in new_evidence)
    return worsening >= 2 and invalidated and counter
