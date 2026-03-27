import numpy as np


def sharpe_ratio(returns: np.ndarray, risk_free_rate: float = 0.0) -> float:
    excess = returns - risk_free_rate
    volatility = np.std(excess)
    if volatility == 0:
        return 0.0
    return float(np.mean(excess) / volatility)


def max_drawdown(equity_curve: np.ndarray) -> float:
    peaks = np.maximum.accumulate(equity_curve)
    drawdowns = (equity_curve - peaks) / peaks
    return float(np.min(drawdowns))

