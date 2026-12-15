from fastapi import FastAPI, status
from fastapi.responses import JSONResponse
from sqlalchemy import text
from sqlalchemy.exc import SQLAlchemyError

from src.api.error_handlers import register_error_handlers
from src.api.routes import api_router
from src.core.config import get_settings
from src.db.session import engine

settings = get_settings()

app = FastAPI(
    title=settings.app_name,
    version=settings.app_version,
    description=(
        "Backend API for monitoring user movie ratings, watchlists, "
        "audit history, and cinema analytics."
    ),
)

register_error_handlers(app)
app.include_router(api_router)


@app.get("/health", tags=["Health"])
def health_check() -> JSONResponse:
    """Verify API availability and PostgreSQL connectivity."""
    try:
        with engine.connect() as conn:
            conn.execute(text("SELECT 1"))
        return JSONResponse(
            status_code=status.HTTP_200_OK,
            content={"status": "ok", "database": "connected"},
        )
    except SQLAlchemyError as exc:
        return JSONResponse(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            content={"status": "degraded", "database": "disconnected", "detail": str(exc)},
        )
