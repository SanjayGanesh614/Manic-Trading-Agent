# Multi-Agent Trading System (Codex)

This project provides a message-driven multi-agent architecture for trading simulation.

## Agents

- `MarketAnalystAgent`: technical signal generation
- `SentimentAgent`: sentiment signal generation
- `StrategyAgent`: combines signals into candidate orders
- `RiskManagerAgent`: sizes and gates orders
- `ExecutionAgent`: executes simulated trades and tracks portfolio
- `TrainerAgent`: updates strategy weights from user feedback text

## Run

```powershell
python .\multi_agent_trader.py --cycles 12 --feedback "good strategy but reduce risk"
```

## Notes

- This is a **simulation** for research/prototyping, not financial advice.
- "Best" trading performance cannot be guaranteed in live markets.
- You can train behavior online by changing `--feedback` phrases.
