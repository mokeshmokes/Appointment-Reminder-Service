"""
Centralized logging configuration.
All modules import `get_logger(__name__)` to get a named logger.

Log format:
    2024-01-15 10:30:00,123 | INFO     | reminder        | ⏱ Checking appointments...

Logs go to:
    - Console (stdout)
    - logs/app.log (rotating, max 5 MB × 3 backups)
"""

import logging
import os
from logging.handlers import RotatingFileHandler

# ── Ensure logs/ directory exists ─────────────────────────────────────────────
LOG_DIR = "logs"
os.makedirs(LOG_DIR, exist_ok=True)

# ── Shared formatter ──────────────────────────────────────────────────────────
_FORMATTER = logging.Formatter(
    fmt="%(asctime)s | %(levelname)-8s | %(name)-16s | %(message)s",
    datefmt="%Y-%m-%d %H:%M:%S",
)


def _build_root_logger(level: str = "INFO") -> None:
    """Configure the root logger once at startup."""
    root = logging.getLogger()

    # Avoid adding duplicate handlers if called more than once
    if root.handlers:
        return

    root.setLevel(getattr(logging, level.upper(), logging.INFO))

    # Console handler
    console_handler = logging.StreamHandler()
    console_handler.setFormatter(_FORMATTER)
    root.addHandler(console_handler)

    # Rotating file handler
    file_handler = RotatingFileHandler(
        filename=os.path.join(LOG_DIR, "app.log"),
        maxBytes=5 * 1024 * 1024,   # 5 MB
        backupCount=3,
        encoding="utf-8",
    )
    file_handler.setFormatter(_FORMATTER)
    root.addHandler(file_handler)


def get_logger(name: str) -> logging.Logger:
    """
    Return a named logger.  Call once per module:
        logger = get_logger(__name__)
    """
    # Initialise root logger on first call (uses INFO by default;
    # main.py calls _build_root_logger again with the configured level)
    _build_root_logger()
    return logging.getLogger(name)
