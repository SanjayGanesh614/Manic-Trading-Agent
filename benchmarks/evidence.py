from dataclasses import dataclass
from datetime import datetime

@dataclass
class Evidence:
    """Structured representation of a piece of evidence used in benchmarks.

    Attributes
    ----------
    evidence_id: str
        Unique identifier for the evidence item.
    dimension: str
        Evidence dimension, e.g., "spot", "derivatives", "onchain", "news", "sentiment".
    direction: str
        Market direction implied by the evidence ("up" or "down").
    strength: float
        Normalized strength (0.0‑1.0) of the signal.
    reliability: float
        Confidence in the source (0.0‑1.0).
    time_horizon: str
        Expected time horizon, e.g., "short", "medium", "long".
    timestamp: datetime
        When the evidence was observed or fetched.
    source_name: str
        Human‑readable name of the source.
    url_or_tool: str
        Identifier of the API endpoint, tool, or URL.
    why_it_matters: str
        Brief rationale for why this evidence influences the decision.
    """
    evidence_id: str
    dimension: str
    direction: str
    strength: float
    reliability: float
    time_horizon: str
    timestamp: datetime
    source_name: str
    url_or_tool: str
    why_it_matters: str
