"""
main.py — FastAPI application factory.

Registers all routers and configures middleware.
"""

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.api.routes.auth import router as auth_router
from app.core.config import settings

app = FastAPI(
    title="Event Ticket Booking API",
    description="RESTful API for browsing and booking event tickets.",
    version="1.0.0",
    docs_url="/docs",
    redoc_url="/redoc",
)

# ── CORS ──────────────────────────────────────────────────────────────────────
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origins_list,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


# ── Health check ──────────────────────────────────────────────────────────────
@app.get("/health", tags=["health"])
def health_check() -> dict:
    """Liveness probe used by Docker healthcheck and load balancers."""
    return {"status": "ok"}


# ── Routers ───────────────────────────────────────────────────────────────────
app.include_router(auth_router, prefix="/api/auth", tags=["auth"])

# Events and bookings routers are registered as they are implemented:
# from app.api.routes.events import router as events_router
# from app.api.routes.bookings import router as bookings_router
# app.include_router(events_router, prefix="/api/events", tags=["events"])
# app.include_router(bookings_router, prefix="/api/bookings", tags=["bookings"])
