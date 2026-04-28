from protocols import MessageBus
from agents.risk_agent import RiskAgent
from protocols import Message


def test_risk_gating_max_position_violation():
    bus = MessageBus()
    risk = RiskAgent("risk", bus)
    bus.register("executor")
    bus.send(
        Message(
            sender="strategy",
            recipient="risk",
            type="candidate_order",
            payload={"side": "buy", "confidence": 1.0},
        )
    )
    violations = risk.run({"volatility": 0.0}, position_units=30.0, cycle=1, trace_id="t")
    assert violations >= 1
    out = bus.receive_all("executor")
    assert out[0].payload["allow"] is False

