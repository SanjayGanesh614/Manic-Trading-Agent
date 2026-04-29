# Codex Multi-Agent Benchmark Framework

Simulation-only, Codex-native multi-agent benchmark system for trading/research orchestration quality.

## Safety

- This framework is for simulation and benchmarking.
- It does not connect to brokers and does not guarantee profit.

## Architecture

- `protocols.py`: strict message schema and bus contracts
- `agents/`: one module per agent role
- `benchmarks/`: deterministic scenarios + scoring helpers
- `multi_agent_benchmark.py`: CLI runner
- `reports/`: JSON and Markdown benchmark outputs
- `tests/`: baseline tests for routing, risk gating, and scoring

## Run

```powershell
python .\multi_agent_benchmark.py --scenario all --seeds 5 --feedback "good trend follow but more conservative"
```

If Python launcher is installed instead:

```powershell
py .\multi_agent_benchmark.py --scenario all --seeds 5 --feedback "good trend follow but more conservative"
```

## CLI

- `--scenario` = `all|trending|mean_reverting|shock|csv`
- `--seeds` = number of deterministic seeds per scenario
- `--feedback` = user feedback string used for online adaptation
- `--config` = optional JSON config for variant definitions
- `--csv-path` = CSV input with `price` column for `--scenario csv`

## Config format

```json
{
  "variants": [
    {"name": "balanced", "analysis_weight": 0.55, "risk_base": 1.0},
    {"name": "conservative", "analysis_weight": 0.60, "risk_base": 0.8},
    {"name": "aggressive", "analysis_weight": 0.50, "risk_base": 1.2}
  ]
}
```

## Acceptance Mapping

- Multi-agent, message-driven, supervisor-controlled: yes
- Structured protocol with trace metadata: yes
- Retry + fallback and heartbeats: yes
- Full cycle logs for post-run analysis: yes
- Feedback-driven online adaptation and state persistence (`state_*.json`): yes
- Scenario benchmarking with seed-wise stats and variant ranking: yes

## Manic Runner

An upgraded benchmark runner for the Manic trading benchmark is available at
[manic_benchmark_runner.py](<C:\Users\ASUS\Documents\New project\manic_benchmark_runner.py>).

It adds:

- mandatory T1 evidence validation
- fail-closed T2 dimension coverage
- stronger T3 evidence-linked regime change logic
- deeper T5 numeric threshold and scenario-tree reasoning
