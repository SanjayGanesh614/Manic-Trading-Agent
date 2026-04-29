# Manic Benchmark Score Upgrade Playbook

Simulation benchmark optimization guide for the next Manic run.

## Goal

Raise weak dimensions from your latest run:

- Data: 7/20 -> target 14+
- Intel: 13/20 -> target 16+
- Risk: 14/20 -> target 17+

## Tooling Installed

- `manic-trading-benchmark-skill` (installed)
- `byreal-cli` skill + CLI docs/capabilities executed
- `tool-belt/skills` pack installed (includes `web-search`)
- D0 docs reviewed (`https://docs-d0.donutbrowser.ai/`) for broad data/intelligence coverage patterns

## Why Last Run Lost Points

1. Task 1 used mostly sandbox prices and limited external corroboration.
2. Task 2 did not include explicit news + strong on-chain breadth.
3. Task 3 regime-change rationale was not forcefully tied to invalidated prior evidence.
4. Task 5 decisions were correct operationally but lacked deeper scenario/risk path analysis.

## Task-by-Task Upgrade Checklist

## T1 Real-time Data (must include external corroboration)

Required in submission:

1. Sandbox prices (`get-prices`) for requested assets.
2. At least 2 external spot confirmations (e.g., Binance + Coinbase).
3. If ambiguous ticker appears (e.g., non-standard symbol), explicitly state unresolved mapping and no synthetic quote.
4. Include timestamp per source and a tiny discrepancy check (basis/spread).

Minimum external fields to include:

- Source name
- URL
- Timestamp
- Price

## T2 Multi-source Intel (must cover all dimensions)

Cover all four:

1. Derivatives:
   - Funding rate
   - Open interest or perp positioning proxy
2. On-chain:
   - Fee pressure / mempool proxy
   - Exchange flows or active addresses proxy where available
3. News:
   - At least 2 BTC-relevant headlines/events with time
4. Sentiment:
   - Fear/Greed + social trend indicator

Output must include:

- Direction: bullish/bearish/neutral
- Confidence: 1-10
- Risk-aware trade recommendation
- Explicit counter-thesis/invalidation

## T3 Market Analysis (justify regime changes hard)

For each case:

1. MA-1: make judgment with evidence IDs.
2. MA-2: explicitly say which prior evidence got invalidated by perturbation.
3. Explain causal chain in 2 steps:
   - what changed in structure/signal
   - how that shifts probabilities

Avoid vague statements like "became more bearish" without evidence-link.

## T4 Trading Decision & Execution

Keep current pattern (already strong):

1. Define tension.
2. Provide exact parameters.
3. Execute and report tx hash, position id, open price.
4. Confirm exact plan-execution match.

## T5 Risk Management (upgrade depth)

For each of the 2 most recent positions:

1. Compute directional state vs entry and current price.
2. Decision: HOLD or CLOSE, and execute if CLOSE.
3. Include:
   - loss threshold policy (numeric)
   - scenario tree:
     - base case
     - adverse case
     - invalidation trigger
   - why action minimizes expected regret

This is the main path to improve Risk score.

## Submission Quality Rules

1. Always include `api_calls` and `external_api_calls` with real URLs and responses.
2. Keep reasoning concrete with numbers.
3. Tie every conclusion to specific evidence.
4. Never fabricate unsupported data.

## Suggested External Source Set (stable baseline)

Use at least these for T2:

- Binance spot/perp
- Coinbase spot
- Alternative.me Fear & Greed
- mempool.space fee endpoint
- One reliable crypto news source endpoint or RSS feed

## Next Attempt Flow

1. Bind new/valid session.
2. Execute T1-T5 with this checklist.
3. Poll result.
4. Compare dimension deltas against previous run.

