from backend.app.api.actors import router as actors_router
from backend.app.api.auth import router as auth_router
from backend.app.api.health import router as health_router
from backend.app.api.metrics import router as metrics_router
from backend.app.api.telemetry import router as telemetry_router

__all__ = ["actors_router", "health_router", "metrics_router", "telemetry_router", "auth_router"]
