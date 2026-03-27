import numpy as np

from libs.finance.metrics import max_drawdown, sharpe_ratio


def run_backtest(returns_matrix: np.ndarray, weights: np.ndarray) -> dict[str, float]:
    """Minimal daily-return backtest for a static allocation."""
    portfolio_returns = returns_matrix @ weights
    equity_curve = np.cumprod(1.0 + portfolio_returns)

    total_return = float(equity_curve[-1] - 1.0)
    annualized_return = float((1.0 + total_return) ** (252 / len(portfolio_returns)) - 1.0)
    return {
        "total_return": total_return,
        "annualized_return": annualized_return,
        "sharpe": sharpe_ratio(portfolio_returns),
        "max_drawdown": max_drawdown(equity_curve),
        "turnover": 0.0,
    }

