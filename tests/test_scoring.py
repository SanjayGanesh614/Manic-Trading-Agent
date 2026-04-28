from benchmarks.scoring import weighted_benchmark_score


def test_scoring_penalizes_violations_and_drawdown():
    high = weighted_benchmark_score(
        net_return=0.10, max_drawdown=0.02, sharpe_like=1.5, win_rate=0.60, turnover=100, violations=0
    )
    low = weighted_benchmark_score(
        net_return=0.10, max_drawdown=0.15, sharpe_like=0.3, win_rate=0.45, turnover=500, violations=12
    )
    assert high > low

