"""
Database engine and session factory.
Uses connection pooling tuned for Supabase's PgBouncer pooler.
"""

from sqlalchemy import create_engine, text
from sqlalchemy.orm import sessionmaker, declarative_base
from config import settings
from logger import get_logger

logger = get_logger(__name__)

# ── Engine ────────────────────────────────────────────────────────────────────
# Supabase uses PgBouncer in transaction mode — keep pool small and
# disable prepared statements (pool_pre_ping keeps stale connections healthy).
engine = create_engine(
    settings.DATABASE_URL,
    pool_size=5,
    max_overflow=10,
    pool_pre_ping=True,          # test connection before handing it out
    pool_recycle=300,            # recycle connections every 5 minutes
    connect_args={
        "connect_timeout": 10,
        "options": "-c timezone=UTC",
    },
)

SessionLocal = sessionmaker(bind=engine, autocommit=False, autoflush=False)

Base = declarative_base()


# ── Helpers ───────────────────────────────────────────────────────────────────

def get_db():
    """FastAPI dependency — yields a DB session and always closes it."""
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


def check_db_connection() -> bool:
    """
    Ping the database.  Returns True if reachable, False otherwise.
    Used at startup to give an early warning if the DB is unreachable.
    """
    try:
        with engine.connect() as conn:
            conn.execute(text("SELECT 1"))
        logger.info("✅ Database connection verified.")
        return True
    except Exception as exc:
        logger.error(f"❌ Database connection failed: {exc}")
        return False
