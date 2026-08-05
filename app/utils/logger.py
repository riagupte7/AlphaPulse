"""
Logging utilities for AlphaPulse.

Provides module-level functions to set up root console and rotating file handlers
without Java-style static class wrappers.
"""

import logging
import logging.handlers
from pathlib import Path
from typing import Optional

from app.utils.config import get_config

_LOGGING_CONFIGURED = False


def setup_logger(log_level: Optional[str] = None) -> None:
    """
    Configure root rotating file and formatted console loggers.
    Safe to call repeatedly; initializes handlers only once per Python runtime.
    """
    global _LOGGING_CONFIGURED
    if _LOGGING_CONFIGURED:
        return

    config = get_config()
    log_cfg = config["LOGGING"]
    level_str = log_level or log_cfg["LOG_LEVEL"]
    level = getattr(logging, level_str.upper(), logging.INFO)

    log_dir = config["PATHS"]["LOGS_DIR"]
    log_dir.mkdir(parents=True, exist_ok=True)
    log_file_path = log_dir / log_cfg["LOG_FILE"]

    # Standard quantitative log format
    formatter = logging.Formatter(
        "[%(asctime)s] [%(levelname)s] [%(name)s]: %(message)s",
        datefmt="%Y-%m-%d %H:%M:%S"
    )

    # Console stream handler
    console_handler = logging.StreamHandler()
    console_handler.setFormatter(formatter)
    console_handler.setLevel(level)

    # Rotating disk file handler
    file_handler = logging.handlers.RotatingFileHandler(
        filename=log_file_path,
        maxBytes=log_cfg["MAX_LOG_SIZE_BYTES"],
        backupCount=log_cfg["BACKUP_COUNT"],
        encoding="utf-8"
    )
    file_handler.setFormatter(formatter)
    file_handler.setLevel(level)

    root_logger = logging.getLogger()
    root_logger.setLevel(level)
    root_logger.addHandler(console_handler)
    root_logger.addHandler(file_handler)

    _LOGGING_CONFIGURED = True


def get_logger(name: str) -> logging.Logger:
    """
    Retrieve a standard Python logger configured with AlphaPulse formatting.
    
    Args:
        name: Name of the invoking module (typically __name__).
    """
    if not _LOGGING_CONFIGURED:
        setup_logger()
    return logging.getLogger(name)
