"""
Appointment Reminder System — FastAPI entry point.

Startup sequence:
    1. Configure logging
    2. Verify database connection
    3. Create any missing tables
    4. Start background reminder scheduler
    5. Mount API routers
"""

from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from config import settings
from logger import _build_root_logger, get_logger
from database import engine, check_db_connection
import models
from routes import appointment, users, export, admin_auth, analytics, notification_logs

# Initialise logging as early as possible
_build_root_logger(settings.LOG_LEVEL)
logger = get_logger(__name__)


# ── Lifespan (startup / shutdown) ─────────────────────────────────────────────

@asynccontextmanager
async def lifespan(app: FastAPI):
    # ── STARTUP ───────────────────────────────────────────────────────────────
    logger.info("🚀 Starting Appointment Reminder System v%s", app.version)

    # 1. Verify DB is reachable
    check_db_connection()

    # 2. Run DB migration (safe — checks before altering, idempotent)
    try:
        from migrate import run as run_migration
        run_migration()
        logger.info("✅ Database migration complete.")
    except Exception as exc:
        logger.error("❌ Migration error (non-fatal): %s", exc)

    # 3. Create tables that don't exist yet (safe — won't drop existing data)
    try:
        models.Base.metadata.create_all(bind=engine)
        logger.info("✅ Database tables verified / created.")
    except Exception as exc:
        logger.error("❌ Failed to create tables: %s", exc)

    # 4. Start the background scheduler explicitly — importing reminder here
    #    only loads the module; the scheduler does NOT auto-start on import.
    #    start_scheduler() is idempotent (safe if called more than once).
    from reminder import start_scheduler
    start_scheduler()
    logger.info("✅ Background scheduler is running (interval: 1 min).")

    yield  # ── application is live ──────────────────────────────────────────

    # ── SHUTDOWN ──────────────────────────────────────────────────────────────
    from reminder import scheduler
    if scheduler.running:
        scheduler.shutdown(wait=False)
        logger.info("🛑 Scheduler stopped.")
    logger.info("👋 Application shutdown complete.")


# ── App instance ──────────────────────────────────────────────────────────────

app = FastAPI(
    title="Appointment Reminder System",
    description=(
        "Production-ready appointment scheduling API with automatic email/SMS "
        "reminders, user management, and full CRUD operations."
    ),
    version="2.0.0",
    lifespan=lifespan,
)

# ── Middleware ────────────────────────────────────────────────────────────────
# IMPORTANT: allow_origins=["*"] cannot be used with allow_credentials=True —
# browsers reject this combination per the CORS spec.
# List origins explicitly instead.

ALLOWED_ORIGINS = [
    "http://localhost:5173",    # Vite dev server
    "http://127.0.0.1:5173",   # Vite dev server (IP form)
    "http://localhost:3000",    # fallback CRA / other dev servers
    "http://127.0.0.1:8000",   # direct backend access
]

app.add_middleware(
    CORSMiddleware,
    allow_origins=ALLOWED_ORIGINS,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


# ── Routers ───────────────────────────────────────────────────────────────────

app.include_router(users.router)
app.include_router(appointment.router)
app.include_router(export.router)
app.include_router(admin_auth.router)
app.include_router(analytics.router)
app.include_router(notification_logs.router)


# ── Health check ──────────────────────────────────────────────────────────────

@app.get("/", tags=["Health"], summary="Health check")
def home():
    return {
        "status": "ok",
        "message": "Appointment Reminder API is running 🚀",
        "version": app.version,
    }


@app.get("/health", tags=["Health"], summary="Detailed health check")
def health():
    db_ok = check_db_connection()
    return {
        "status": "ok" if db_ok else "degraded",
        "database": "connected" if db_ok else "unreachable",
        "scheduler": "running",
        "version": app.version,
    }
