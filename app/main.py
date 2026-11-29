"""
Zakki Portfolio API — FastAPI Backend
Entry point for the application.
"""
from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse

from app.core.config import settings
from app.middleware.rate_limit import RateLimitMiddleware
from app.middleware.security import SecurityHeadersMiddleware
from app.routers import (
    analytics,
    blog,
    chat,
    contact,
    github,
    health,
    profile,
)


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Application lifespan — startup and shutdown."""
    # Startup: optionally initialise DB connection pool
    from app.core.database import Base, engine  # noqa: F401
    yield
    # Shutdown: dispose connections
    if engine:
        await engine.dispose()


app = FastAPI(
    title=settings.app_name,
    description="Portfolio API for Mohammad Zakki Adnaan P — Python Backend Developer",
    version="1.0.0",
    docs_url="/api/docs" if settings.app_env != "production" else None,
    redoc_url="/api/redoc" if settings.app_env != "production" else None,
    openapi_url="/api/openapi.json" if settings.app_env != "production" else None,
    lifespan=lifespan,
)

# ── CORS ───────────────────────────────────────────────────────────────
allowed_origins = [o.strip() for o in settings.allowed_origins.split(",") if o.strip()]
app.add_middleware(
    CORSMiddleware,
    allow_origins=allowed_origins if allowed_origins else ["*"],
    allow_credentials=False,
    allow_methods=["GET", "POST"],
    allow_headers=["Content-Type", "Accept", "X-Request-ID"],
    max_age=600,
)

# ── Custom middleware ───────────────────────────────────────────────────
app.add_middleware(SecurityHeadersMiddleware)
app.add_middleware(RateLimitMiddleware)

# ── Routers ────────────────────────────────────────────────────────────
API_PREFIX = "/api/v1"

app.include_router(health.router, prefix=API_PREFIX, tags=["Health"])
app.include_router(profile.router, prefix=API_PREFIX, tags=["Profile"])
app.include_router(github.router, prefix=API_PREFIX, tags=["GitHub"])
app.include_router(contact.router, prefix=API_PREFIX, tags=["Contact"])
app.include_router(chat.router, prefix=API_PREFIX, tags=["AI Chat"])
app.include_router(analytics.router, prefix=API_PREFIX, tags=["Analytics"])
app.include_router(blog.router, prefix=API_PREFIX, tags=["Blog"])


@app.exception_handler(404)
async def not_found_handler(request, exc):
    return JSONResponse(
        status_code=404,
        content={"detail": "Resource not found", "status": 404},
    )


@app.exception_handler(500)
async def server_error_handler(request, exc):
    return JSONResponse(
        status_code=500,
        content={"detail": "Internal server error", "status": 500},
    )
