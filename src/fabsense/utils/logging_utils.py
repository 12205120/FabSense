"""Configurable console and rotating-file logging utilities."""

from __future__ import annotations

import logging
import sys
from logging.handlers import RotatingFileHandler
from pathlib import Path

from fabsense.utils.paths import ensure_directory

DEFAULT_LOG_FORMAT = "%(asctime)s | %(levelname)s | %(name)s | %(message)s"
DEFAULT_DATE_FORMAT = "%Y-%m-%dT%H:%M:%S"


def _resolve_log_level(level: int | str) -> int:
    if isinstance(level, int):
        return level
    normalized = level.strip().upper()
    if normalized not in logging.getLevelNamesMapping():
        raise ValueError(f"Unsupported logging level: {level!r}")
    return logging.getLevelNamesMapping()[normalized]


def setup_logger(
    name: str = "fabsense",
    *,
    level: int | str = "INFO",
    log_dir: str | Path | None = None,
    log_filename: str = "fabsense.log",
    console: bool = True,
    max_bytes: int = 5 * 1024 * 1024,
    backup_count: int = 3,
    fmt: str = DEFAULT_LOG_FORMAT,
    date_fmt: str = DEFAULT_DATE_FORMAT,
    reset_handlers: bool = False,
) -> logging.Logger:
    """Configure and return an idempotent logger with console and/or file output."""
    resolved_level = _resolve_log_level(level)
    logger = logging.getLogger(name)
    logger.setLevel(resolved_level)
    logger.propagate = False

    if reset_handlers:
        for existing in list(logger.handlers):
            existing.close()
            logger.removeHandler(existing)

    formatter = logging.Formatter(fmt=fmt, datefmt=date_fmt)

    if console and not any(
        type(handler) is logging.StreamHandler for handler in logger.handlers
    ):
        stream_handler = logging.StreamHandler(sys.stdout)
        stream_handler.setLevel(resolved_level)
        stream_handler.setFormatter(formatter)
        logger.addHandler(stream_handler)

    if log_dir is not None:
        target_dir = ensure_directory(log_dir)
        log_path = (target_dir / log_filename).resolve()
        has_file_handler = any(
            isinstance(handler, RotatingFileHandler)
            and Path(handler.baseFilename).resolve() == log_path
            for handler in logger.handlers
        )
        if not has_file_handler:
            file_handler = RotatingFileHandler(
                log_path,
                maxBytes=max_bytes,
                backupCount=backup_count,
                encoding="utf-8",
            )
            file_handler.setLevel(resolved_level)
            file_handler.setFormatter(formatter)
            logger.addHandler(file_handler)

    return logger


def get_logger(name: str = "fabsense") -> logging.Logger:
    """Return a named logger (child of ``fabsense`` namespace if unprefixed)."""
    if name == "fabsense" or name.startswith("fabsense."):
        return logging.getLogger(name)
    return logging.getLogger(f"fabsense.{name}")
