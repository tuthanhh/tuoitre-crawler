"""Utility helpers for writing crawler logs to a local .log file."""

from __future__ import annotations

import logging
from pathlib import Path
from typing import Optional


_LOG_DIR = Path(__file__).resolve().parent
_LOG_PATH = _LOG_DIR / "default.log"


def _get_logger(name: str = "default") -> logging.Logger:
    """Return a module-level logger configured to write into our log file."""

    logger = logging.getLogger(name)
    if logger.handlers:
        return logger

    _LOG_DIR.mkdir(parents=True, exist_ok=True)

    handler = logging.FileHandler(_LOG_PATH, mode="a", encoding="utf-8")
    formatter = logging.Formatter(
        fmt="%(asctime)s - %(levelname)s - %(name)s - %(message)s",
        datefmt="%Y-%m-%d %H:%M:%S",
    )
    handler.setFormatter(formatter)

    logger.setLevel(logging.INFO)
    logger.addHandler(handler)
    logger.propagate = False
    return logger


def log_text(
    text: str, level: int = logging.INFO, *, logger_name: Optional[str] = None
) -> None:
    """Append a log entry to the crawler log file located next to this module."""

    logger = _get_logger(logger_name or "default")
    logger.log(level, text)
