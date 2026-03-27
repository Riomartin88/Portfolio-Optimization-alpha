import numpy as np
from fastapi import APIRouter, HTTPException

from libs.data_contracts.optimization import OptimizeRequest, OptimizeResponse
from libs.optimization.mean_variance import (
    expected_portfolio_stats,
    optimize_max_sharpe_long_only,
)

router = APIRouter()


@router.post("/optimize", response_model=OptimizeResponse)
def optimize_portfolio(request: OptimizeRequest) -> OptimizeResponse:
    if request.objective != "max_sharpe":
        raise HTTPException(status_code=400, detail="Only max_sharpe is supported in MVP")
    if not request.constraints.long_only:
        raise HTTPException(status_code=400, detail="MVP supports long_only only")

    mu = np.array(request.expected_returns, dtype=float)
    cov = np.array(request.covariance, dtype=float)

    try:
        weights = optimize_max_sharpe_long_only(
            expected_returns=mu,
            covariance=cov,
            max_weight=request.constraints.max_weight,
        )
    except Exception as exc:  # noqa: BLE001
        raise HTTPException(status_code=400, detail=f"Optimization failed: {exc}") from exc

    exp_ret, exp_risk = expected_portfolio_stats(weights, mu, cov)
    return OptimizeResponse(
        portfolio_id=request.portfolio_id,
        objective=request.objective,
        universe=request.universe,
        optimized_weights=weights.round(8).tolist(),
        expected_return=exp_ret,
        expected_risk=exp_risk,
    )

