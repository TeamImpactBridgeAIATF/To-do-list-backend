from fastapi import FastAPI, Request, Response
from fastapi.middleware.cors import CORSMiddleware
from slowapi import _rate_limit_exceeded_handler
from slowapi.errors import RateLimitExceeded

from app.core.config import settings
from app.core.limiter import limiter
from app.routers import health
from app.routers import auth as auth_router
from app.routers import lists as lists_router
from app.routers import items as items_router
from app.routers.admin import users as admin_users_router
from app.routers.admin import data_recovery as admin_recovery_router
from app.routers.admin import config as admin_config_router
from app.routers.admin import stats as admin_stats_router


def create_app() -> FastAPI:
    # In production, hide the interactive docs from public — they reveal the
    # full API surface to automated scanners and crawlers.
    docs_url    = "/docs"    if settings.ENVIRONMENT == "development" else None
    redoc_url   = "/redoc"   if settings.ENVIRONMENT == "development" else None
    openapi_url = "/openapi.json" if settings.ENVIRONMENT == "development" else None

    app = FastAPI(
        title=settings.PROJECT_NAME,
        version="0.1.0",
        debug=settings.DEBUG,
        docs_url=docs_url,
        redoc_url=redoc_url,
        openapi_url=openapi_url,
    )

    # Attach rate limiter state and exception handler
    app.state.limiter = limiter
    app.add_exception_handler(RateLimitExceeded, _rate_limit_exceeded_handler)

    app.add_middleware(
        CORSMiddleware,
        allow_origins=settings.BACKEND_CORS_ORIGINS,
        allow_credentials=True,
        allow_methods=["*"],
        allow_headers=["*"],
    )

    # ── Security headers middleware ────────────────────────────────────────
    # Applied to every response. Protects against clickjacking, MIME sniffing,
    # information leakage, and gives browsers a strict referrer policy.
    @app.middleware("http")
    async def add_security_headers(request: Request, call_next) -> Response:
        response = await call_next(request)
        # Prevent this API from being framed (clickjacking)
        response.headers["X-Frame-Options"] = "DENY"
        # Stop browsers guessing content types
        response.headers["X-Content-Type-Options"] = "nosniff"
        # Don't send referrer to cross-origin destinations
        response.headers["Referrer-Policy"] = "strict-origin-when-cross-origin"
        # Restrict what resources the API response may load/use
        response.headers["Content-Security-Policy"] = "default-src 'none'; frame-ancestors 'none'"
        response.headers["Permissions-Policy"] = "geolocation=(), microphone=(), camera=()"
        # Only allow HTTPS in production
        if settings.ENVIRONMENT != "development":
            response.headers["Strict-Transport-Security"] = (
                "max-age=31536000; includeSubDomains"
            )
        # Remove the server banner — don't advertise the stack
        if "server" in response.headers:
            del response.headers["server"]
        if "x-powered-by" in response.headers:
            del response.headers["x-powered-by"]
        return response

    # Health checks — single canonical path, consistent with the rest of the API.
    app.include_router(health.router)

    # Auth
    app.include_router(auth_router.router)

    # Lists
    app.include_router(lists_router.router)

    # Items (nested under lists)
    app.include_router(items_router.router)

    # Admin - User Management
    app.include_router(admin_users_router.router)

    # Admin - Data Recovery
    app.include_router(admin_recovery_router.router)

    # Admin - System Configuration
    app.include_router(admin_config_router.router)

    # Admin - Statistics
    app.include_router(admin_stats_router.router)

    @app.get("/")
    async def root() -> dict[str, str]:
        return {"message": f"Welcome to {settings.PROJECT_NAME} API"}

    return app


app = create_app()
