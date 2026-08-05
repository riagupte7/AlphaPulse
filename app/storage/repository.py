"""
High-level Storage Repository for AlphaPulse.

Exposes clean simple functions (save_data, load_data) to manage data persistence categories
while maintaining separation from low-level Parquet handler mechanics.
"""

from pathlib import Path
import pandas as pd
from typing import Optional, List, Dict, Any

from app.storage.parquet_handler import write_parquet_atomic, read_parquet_dataset
from app.utils.config import get_config
from app.utils.logger import get_logger

logger = get_logger(__name__)


def save_data(df: pd.DataFrame, category: str = "processed", filename: str = "latest_data.parquet") -> str:
    """
    Save analytical DataFrame to the project storage warehouse under specified domain category.
    
    Args:
        df: Processed or sentiment-scored DataFrame to persist.
        category: Storage grouping ('processed', 'raw', 'signals').
        filename: Destination target Parquet filename.
        
    Returns:
        Absolute string path to the saved dataset file.
    """
    if df is None or df.empty:
        logger.warning("save_data called with empty DataFrame for category '%s'", category)
        return ""
        
    config = get_config()
    base_dir = config["PATHS"]["PARQUET_DATA"] / category
    base_dir.mkdir(parents=True, exist_ok=True)
    
    target_path = base_dir / filename
    logger.info("Persisting %d records to repository category '%s' -> %s", len(df), category, filename)
    
    success = write_parquet_atomic(df, target_path)
    return str(target_path) if success else ""


def load_data(category: str = "processed", filename: str = "latest_data.parquet") -> pd.DataFrame:
    """
    Load persisted dataset from storage repository category.
    
    Args:
        category: Storage grouping name ('processed', 'signals').
        filename: Target dataset filename to retrieve.
        
    Returns:
        Loaded Pandas DataFrame.
    """
    config = get_config()
    target_path = config["PATHS"]["PARQUET_DATA"] / category / filename
    
    logger.info("Retrieving repository data from category '%s' -> %s", category, filename)
    return read_parquet_dataset(target_path)


def save_signals(signals: List[Dict[str, Any]], filename: str = "latest_signals.parquet") -> str:
    """
    Persist generated quantitative trading signals array to repository storage.
    
    Args:
        signals: Array of structured trading signal dictionaries.
        filename: Target filename for signals table.
        
    Returns:
        String path to saved signals file.
    """
    if not signals:
        return ""
    df = pd.DataFrame(signals)
    return save_data(df, category="signals", filename=filename)


def load_signals(filename: str = "latest_signals.parquet") -> List[Dict[str, Any]]:
    """
    Load persisted quantitative trading signals into dictionary record structures.
    """
    df = load_data(category="signals", filename=filename)
    if df.empty:
        return []
    return df.to_dict(orient="records")
