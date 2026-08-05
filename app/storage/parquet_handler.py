"""
Low-level columnar Parquet IO handler for AlphaPulse.

Contains strictly underlying read and write logic utilizing atomic temporary staging
files without mixing in high-level domain repository policies.
"""

from pathlib import Path
import pandas as pd
from typing import Union

from app.utils.logger import get_logger

logger = get_logger(__name__)


def write_parquet_atomic(df: pd.DataFrame, file_path: Union[str, Path], compression: str = "snappy") -> bool:
    """
    Serialize a Pandas DataFrame to columnar Apache Parquet format using atomic temporary
    file staging (*.parquet.tmp -> *.parquet) to prevent concurrent UI locking errors.
    
    Args:
        df: Input analytical DataFrame to write.
        file_path: Target disk destination file path.
        compression: Columnar compression codec (default 'snappy').
        
    Returns:
        Boolean indicating writing success status.
    """
    if df is None or df.empty:
        logger.warning("write_parquet_atomic: aborted writing empty DataFrame to %s", str(file_path))
        return False
        
    dest_path = Path(file_path)
    dest_path.parent.mkdir(parents=True, exist_ok=True)
    
    tmp_path = dest_path.with_name(dest_path.name + ".tmp")
    try:
        logger.debug("Writing DataFrame (%d rows) to staging parquet: %s", len(df), tmp_path)
        opt_df = df.copy()
        for cat_col in ["query", "sentiment_label", "username", "author"]:
            if cat_col in opt_df.columns and opt_df[cat_col].dtype == "object":
                opt_df[cat_col] = opt_df[cat_col].astype("category")
        opt_df.to_parquet(tmp_path, index=False, compression=compression)
        
        # Atomic file replacement
        if dest_path.exists():
            dest_path.unlink()
        tmp_path.rename(dest_path)
        
        logger.info("Successfully wrote atomic Parquet file: %s", dest_path)
        return True
    except Exception as err:
        logger.error("Failed atomic Parquet write to %s: %s", str(dest_path), str(err))
        if tmp_path.exists():
            try:
                tmp_path.unlink()
            except Exception:
                pass
        return False


def read_parquet_dataset(file_path: Union[str, Path]) -> pd.DataFrame:
    """
    Load an Apache Parquet file or partitioned directory dataset into memory.
    
    Args:
        file_path: Target Parquet file or folder path.
        
    Returns:
        Loaded Pandas DataFrame.
    """
    target = Path(file_path)
    if not target.exists():
        logger.warning("read_parquet_dataset: path does not exist (%s)", str(target))
        return pd.DataFrame()
        
    try:
        logger.debug("Reading Parquet dataset from: %s", target)
        df = pd.read_parquet(target)
        logger.info("Successfully loaded Parquet dataset (%d rows) from %s", len(df), target.name)
        return df
    except Exception as err:
        logger.error("Failed reading Parquet dataset at %s: %s", str(target), str(err))
        return pd.DataFrame()
