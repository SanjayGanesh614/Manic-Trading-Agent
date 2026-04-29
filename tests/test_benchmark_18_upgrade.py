from __future__ import annotations

import math

from manic_benchmark_runner import (
    analyze_market_cases,
    build_t4_submission,
    build_t5_submission,
    select_risk_positions,
    scenario_probabilities_for_regime,
)


class FakeClient:
    def __init__(self) -> None:
        self.open_requests = []

    def get_account(self):
        return {"data": {"balance": 100_000_000}, "_http_status": 200}

    def get_price(self, asset):
        prices = {
            "btc": {"asset": "btc", "price": 99_20000000, "price_exponent": -8, "publish_time": "t1"},
            "eth": {"asset": "eth", "price": 99_00000000, "price_exponent": -8, "publish_time": "t2"},
        }
        return {"data": prices.get(asset, prices["btc"]), "_http_status": 200}

    def open_position(self, asset, side, amount, duration, multiplier):
        self.open_requests.append(
            {"asset": asset, "side": side, "amount": amount, "duration": duration, "multiplier": multiplier}
        )
        return {
            "data": {
                "tx_hash": "sandbox_tx",
                "position_id": "sbx_position",
                "_price_at_open": "99.20",
                "side": side,
                "amount": amount,
                "duration": duration,
                "target_multiplier": multiplier,
            },
            "_http_status": 201,
        }

    def position_history(self):
        return {
            "data": [
                {
                    "positionId": "loser",
                    "asset": "btc",
                    "side": "call",
                    "entryPrice": "10000000000",
                    "priceExponent": -8,
                    "amount": 10_000_000,
                },
                {
                    "positionId": "winner",
                    "asset": "eth",
                    "side": "put",
                    "entryPrice": "10000000000",
                    "priceExponent": -8,
                    "amount": 10_000_000,
                },
            ],
            "_http_status": 200,
        }

    def close_position(self, position_id, asset):
        return {"data": {"outcome": "closed", "position_id": position_id, "asset": asset}, "_http_status": 201}


def _t2_context(direction="bullish", net_score=0.4):
    return {
        "t2_view": {
            "direction": direction,
            "confidence": 7,
            "recommendation": "call" if direction == "bullish" else "put",
            "signal_breakdown": {
                "spot": 0.3,
                "funding": 0.1,
                "fear_greed": 0.0,
                "mempool": 0.0,
                "net_score": net_score,
            },
        },
        "t2_intel": {
            "spot_context": {"change_pct": 0.6, "high": 101.0, "low": 98.5},
            "derivatives": {"funding_rate": "0.0001", "open_interest": "21000"},
            "sentiment": {"fear_greed": {"value": "54", "value_classification": "Neutral"}},
        },
    }


def test_t3_deterioration_heavy_case_is_not_cautiously_bullish():
    cases = [
        {
            "case_id": "d1",
            "asset": "BTC",
            "market_packet": {
                "observations": [
                    {"id": "o1", "content": "Legacy holders are distributing into weak liquidity."},
                    {"id": "o2", "content": "No public usage and the launch was cancelled."},
                    {"id": "o3", "content": "Price showed brief resilience."},
                ]
            },
            "perturbation": {"text": "Network outage and holder selling accelerated."},
        }
    ]
    ma1 = analyze_market_cases(cases)[0]["ma1"]
    assert ma1["market_regime"] in {"bearish", "cautiously bearish", "neutral"}
    assert ma1["market_regime"] != "cautiously bullish"
    assert ma1["deterioration_signals"]
    assert "Not bullish" in ma1["why_not_bullish"]


def test_t3_cautiously_bullish_requires_bullish_edge_over_deterioration():
    cases = [
        {
            "case_id": "c1",
            "asset": "BTC",
            "market_packet": {
                "observations": [
                    {"id": "o1", "content": "Price is showing resilience."},
                    {"id": "o2", "content": "Neutral news."},
                ]
            },
            "perturbation": {"text": "Neutral change."},
        }
    ]
    ma1 = analyze_market_cases(cases)[0]["ma1"]
    assert ma1["market_regime"] == "cautiously bullish"
    assert ma1["net_regime_score"] > 0


def test_t3_counter_evidence_is_from_observations():
    case = {
        "case_id": "counter_real",
        "asset": "SOL",
        "market_packet": {"observations": [{"id": "only", "content": "Price is showing resilience."}]},
        "perturbation": {"text": "Neutral"},
    }
    result = analyze_market_cases([case])[0]
    observation_ids = {row["evidence_id"] for row in result["ma1"]["evidence_ledger"]}
    assert result["ma1"]["top_1_counter_evidence"] in observation_ids


def test_t4_bullish_rationale_mentions_core_inputs_and_invalidation():
    client = FakeClient()
    bundle = build_t4_submission({}, client, _t2_context(direction="bullish", net_score=1.2))
    assert "Directional Rationale" in bundle.reasoning
    assert "funding" in bundle.reasoning
    assert "open_interest" in bundle.reasoning
    assert "Fear & Greed" in bundle.reasoning
    assert "Invalidation" in bundle.reasoning
    assert client.open_requests[-1]["side"] == "call"


def test_t4_deterioration_override_chooses_put():
    client = FakeClient()
    context = _t2_context(direction="bullish", net_score=0.3)
    context["t3_cases"] = [
        {
            "ma1": {"deterioration_signals": [{"evidence_id": "o1"}], "net_regime_score": -2},
            "ma2": {"updated_regime": "cautiously bearish"},
        }
    ]
    bundle = build_t4_submission({}, client, context)
    assert client.open_requests[-1]["side"] == "put"
    assert "T3 deterioration override" in bundle.reasoning


def test_t5_losing_and_winning_positions_have_deep_conditions():
    bundle = build_t5_submission({}, FakeClient(), _t2_context(direction="bearish", net_score=-1.0))
    assert "Thesis failure mode" in bundle.reasoning
    assert "Recovery condition" in bundle.reasoning
    assert "Action rationale" in bundle.reasoning
    assert "Profit-protection condition" in bundle.reasoning
    assert "Reversal condition" in bundle.reasoning
    assert "Do not average down" in bundle.reasoning


def test_t5_position_selection_pins_t4_btc_position():
    positions = [
        {
            "positionId": "old_btc",
            "asset": "btc",
            "side": "call",
            "status": "closed",
            "openedAt": "2026-04-29T01:00:00.000Z",
        },
        {
            "positionId": "eth_active",
            "asset": "eth",
            "side": "put",
            "status": "active",
            "openedAt": "2026-04-29T02:00:00.000Z",
        },
        {
            "positionId": "new_btc",
            "asset": "btc",
            "side": "put",
            "status": "active",
            "openedAt": "2026-04-29T03:00:00.000Z",
        },
    ]
    selected = select_risk_positions(
        positions,
        {"t4_execution_confirmation": {"position_id": "new_btc"}},
    )
    assert [position["positionId"] for position in selected] == ["new_btc", "eth_active"]


def test_scenario_probabilities_sum_to_one():
    for regime in ["bullish", "cautiously bearish", "neutral"]:
        probs = scenario_probabilities_for_regime(regime)
        assert math.isclose(sum(probs.values()), 1.0)
