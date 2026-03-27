import numpy as np

from libs.optimization.mean_variance import optimize_max_sharpe_long_only


def test_optimizer_returns_valid_weights() -> None:
    mu = np.array([0.09, 0.06, 0.04])
    cov = np.array(
        [
            [0.10, 0.02, 0.01],
            [0.02, 0.08, 0.01],
            [0.01, 0.01, 0.05],
        ]
    )

    weights = optimize_max_sharpe_long_only(mu, cov, max_weight=0.7)

    assert weights.shape == (3,)
    assert np.all(weights >= 0.0)
    assert np.all(weights <= 0.7 + 1e-8)
    assert np.isclose(weights.sum(), 1.0)

