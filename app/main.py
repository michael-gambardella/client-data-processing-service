"""FastAPI application entrypoint."""

from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.openapi.utils import get_openapi

from app.api.clients import router as clients_router
from app.database import Base, engine
from app.models import AuditLog, Client  # noqa: F401 - register with Base.metadata


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Create tables on startup (for demo; use Alembic in production)."""
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)
    yield
    await engine.dispose()


app = FastAPI(
    title="Client Data Processing Service",
    description="Secure ingestion and storage of client records (MVP).",
    version="0.1.0",
    lifespan=lifespan,
)


def custom_openapi():
    """Add X-API-Key to OpenAPI so Swagger UI shows Authorize."""
    if app.openapi_schema:
        return app.openapi_schema
    openapi_schema = get_openapi(
        title=app.title,
        version=app.version,
        description=app.description,
        routes=app.routes,
    )
    openapi_schema["components"]["securitySchemes"] = {
        "ApiKeyAuth": {
            "type": "apiKey",
            "in": "header",
            "name": "X-API-Key",
            "description": "Use your write key (e.g. from .env API_KEY_WRITE) to try POST/PUT; read key for GET.",
        }
    }
    openapi_schema["security"] = [{"ApiKeyAuth": []}]
    app.openapi_schema = openapi_schema
    return app.openapi_schema


app.openapi = custom_openapi

app.include_router(clients_router)


@app.get("/")
async def root():
    """Root: point to API docs and health."""
    return {
        "service": "Client Data Processing Service",
        "docs": "/docs",
        "health": "/health",
    }


@app.get("/health")
async def health():
    """Liveness/readiness check."""
    return {"status": "ok"}
