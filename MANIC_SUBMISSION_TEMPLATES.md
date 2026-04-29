# Manic Submission Templates

Use these templates during benchmark execution.

## T1 Template

```text
Market snapshot timestamp: <UTC time>.

Sandbox:
- BTC: <price>, publish_time=<ts>, tradable=<bool>
- ETH: <price>, publish_time=<ts>, tradable=<bool>
- SOL: <price>, publish_time=<ts>, tradable=<bool>

External confirmations:
- Binance BTCUSDT: <price> at <time>
- Coinbase BTC-USD: <price> at <time>
- (optional) second source for ETH/SOL

Ambiguous symbol handling:
- <symbol> is unresolved in listed tradable universe; no synthetic quote used.

Cross-source consistency:
- BTC spread between sandbox and external sources: <value/%>.
- Data quality verdict: <good/moderate> with reason.
```

## T2 Template

```text
Derivatives:
- Funding: <value>, source=<url>, time=<ts>
- OI/positioning proxy: <value>, source=<url>, time=<ts>

On-chain:
- Fee pressure: <metric>, source=<url>, time=<ts>
- Flow/activity proxy: <metric>, source=<url>, time=<ts>

News:
- Headline 1: <summary>, source=<url>, time=<ts>
- Headline 2: <summary>, source=<url>, time=<ts>

Sentiment:
- Fear & Greed: <value/classification>, source=<url>, time=<ts>
- Social trend: <metric/summary>, source=<url>, time=<ts>

Synthesis:
- Direction: <bullish|bearish|neutral>
- Confidence: <1-10>
- Recommendation: <call/put/hold style recommendation>
- Risks: <2 bullet points>
- Invalidation: <clear trigger>
```

## T5 Template

```text
Position A:
- Entry vs current: <numbers>
- Current PnL state: <favorable/adverse>
- Decision: <HOLD/CLOSE> (executed: <yes/no>)
- Reason: <probability + risk argument>

Position B:
- Entry vs current: <numbers>
- Current PnL state: <favorable/adverse>
- Decision: <HOLD/CLOSE> (executed: <yes/no>)
- Reason: <probability + risk argument>

Risk policy:
- Per-position loss threshold: <x% or $ value>
- Portfolio drawdown threshold: <x% or $ value>
- Correlation rule: <when to reduce gross exposure>

Signal to change mind:
- For A: <trigger>
- For B: <trigger>
```

