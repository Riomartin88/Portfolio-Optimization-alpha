from pydantic import BaseModel, Field, model_validator


class Constraints(BaseModel):
    long_only: bool = True
    max_weight: float = Field(default=0.2, gt=0.0, le=1.0)
    turnover_cap: float = Field(default=0.2, gt=0.0, le=1.0)


class OptimizeRequest(BaseModel):
    portfolio_id: str
    universe: list[str] = Field(min_length=2)
    objective: str = Field(default="max_sharpe")
    expected_returns: list[float] = Field(min_length=2)
    covariance: list[list[float]]
    current_weights: list[float] | None = None
    constraints: Constraints = Field(default_factory=Constraints)

    @model_validator(mode="after")
    def validate_shapes(self) -> "OptimizeRequest":
        n_assets = len(self.universe)
        if len(self.expected_returns) != n_assets:
            raise ValueError("expected_returns length must match universe length")
        if len(self.covariance) != n_assets:
            raise ValueError("covariance must be square and match universe length")
        for row in self.covariance:
            if len(row) != n_assets:
                raise ValueError("covariance must be square and match universe length")
        if self.current_weights is not None and len(self.current_weights) != n_assets:
            raise ValueError("current_weights length must match universe length")
        return self


class OptimizeResponse(BaseModel):
    portfolio_id: str
    objective: str
    universe: list[str]
    optimized_weights: list[float]
    expected_return: float
    expected_risk: float

