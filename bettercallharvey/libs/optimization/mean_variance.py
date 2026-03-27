import numpy as np


def optimize_max_sharpe_long_only(
    expected_returns: np.ndarray,
    covariance: np.ndarray,
    max_weight: float,
) -> np.ndarray:
    """Baseline optimizer with clipping + renormalization.

    This is intentionally simple for MVP scaffolding. It is not a substitute
    for a production solver with full constraint handling.
    """
    inv_cov = np.linalg.pinv(covariance)
    raw_weights = inv_cov @ expected_returns
    raw_weights = np.clip(raw_weights, 0.0, max_weight)
    total = raw_weights.sum()

    if total <= 0:
        return np.ones_like(raw_weights) / len(raw_weights)

    weights = raw_weights / total
    weights = np.clip(weights, 0.0, max_weight)
    return weights / weights.sum()


def expected_portfolio_stats(
    weights: np.ndarray,
    expected_returns: np.ndarray,
    covariance: np.ndarray,
) -> tuple[float, float]:
    exp_return = float(weights @ expected_returns)
    exp_variance = float(weights @ covariance @ weights)
    exp_risk = float(np.sqrt(max(exp_variance, 0.0)))
    return exp_return, exp_risk

