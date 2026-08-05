"""
Central configuration module for AlphaPulse.

Stores search queries, scraping limits, file storage locations, and system parameters
using simple dictionary structures and clean functional interfaces.
"""

import os
from pathlib import Path
from typing import Dict, Any

# Base root directory of the project
ROOT_DIR = Path(__file__).resolve().parent.parent.parent

# Core application settings
CONFIG: Dict[str, Any] = {
    "PROJECT_NAME": "AlphaPulse",
    "VERSION": "0.1.0",
    "TARGET_QUERIES": [
        "$RELIANCE",
        "$TCS",
        "#Nifty50",
        "#BankNifty",
        "$INFY",
        "$HDFCBANK"
    ],
    "SCRAPING": {
        "HEADLESS_BROWSER": True,
        "MAX_ITEMS_PER_QUERY": 500,  # 500 * 6 queries = 3000 capacity to easily exceed minimum
        "TOTAL_TARGET_ITEMS": 2300,  # Aim for 2300 raw items to guarantee >= 2000 after cleaning & dedup
        "SCROLL_ATTEMPTS": 150,
        "SCROLL_PAUSE_TIME": 2.5,
        "MAX_NO_NEW_SCROLLS": 4,
    },
    "PATHS": {
        "RAW_DATA": ROOT_DIR / "data" / "raw",
        "PROCESSED_DATA": ROOT_DIR / "data" / "processed",
        "PARQUET_DATA": ROOT_DIR / "data" / "parquet",
        "LOGS_DIR": ROOT_DIR / "logs",
    },
    "LOGGING": {
        "LOG_LEVEL": os.getenv("LOG_LEVEL", "INFO"),
        "LOG_FILE": "alphapulse.log",
        "MAX_LOG_SIZE_BYTES": 10 * 1024 * 1024,  # 10 MB rotating threshold
        "BACKUP_COUNT": 5,
    }
}


def get_config() -> Dict[str, Any]:
    """Return the application configuration dictionary."""
    return CONFIG


def ensure_directories() -> None:
    """Create physical project directories for data and logs if they do not already exist."""
    paths = CONFIG["PATHS"]
    for name, dir_path in paths.items():
        dir_path.mkdir(parents=True, exist_ok=True)
