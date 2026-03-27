from fastapi import FastAPI

from apps.api.routes.health import router as health_router
from apps.api.routes.optimize import router as optimize_router

app = FastAPI(
    title="BetterCallHarvey API",
    version="0.1.0",
    description="Portfolio optimization API scaffold.",
)

app.include_router(health_router, tags=["system"])
app.include_router(optimize_router, tags=["optimization"])

