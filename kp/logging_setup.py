"""
Logging setup for KinitoPy.

Provides a configured logger with:
- Console handler (INFO level)
- Rotating file handler under the app's save directory (DEBUG level)

The logger name is "kp" and should be reused across modules.
"""
from __future__ import annotations

import logging
import logging.handlers
import pathlib
from typing import Optional

from .config import Config


def setup_logging(cfg: Config) -> logging.Logger:
    logger = logging.getLogger("kp")
    logger.setLevel(logging.DEBUG)

    # Avoid duplicate handlers when re-initialized (e.g., hot-reload)
    if logger.handlers:
        return logger

    # Console handler for interactive runs
    ch = logging.StreamHandler()
    ch.setLevel(logging.INFO)
    ch.setFormatter(logging.Formatter("[%(levelname)s] %(message)s"))

    # File handler for diagnostics and event audit
    log_dir = pathlib.Path(cfg.persistence.save_dir)
    log_dir.mkdir(parents=True, exist_ok=True)
    fh = logging.handlers.RotatingFileHandler(
        filename=str(log_dir / "kinito.log"),
        maxBytes=512 * 1024,
        backupCount=3,
        encoding="utf-8",
    )
    fh.setLevel(logging.DEBUG)
    fh.setFormatter(
        logging.Formatter(
            fmt="%(asctime)s | %(levelname)s | %(name)s | %(message)s",
            datefmt="%Y-%m-%d %H:%M:%S",
        )
    )

    logger.addHandler(ch)
    logger.addHandler(fh)

    logger.debug("Logger initialized.")
    return logger
