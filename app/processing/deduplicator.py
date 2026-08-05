"""
Bounded Stream Deduplicator for AlphaPulse.

Filters duplicate records from historical streams using unique IDs and SHA-256 text content
hashes stored in bounded memory structures to eliminate OOM leak hazards.
"""

import pandas as pd
from collections import OrderedDict
from typing import Dict, Any

from app.utils.helpers import hash_text
from app.utils.logger import get_logger

logger = get_logger(__name__)

# Bounded memory cache (capped at 50,000 hashes)
_HASH_CACHE: OrderedDict[str, bool] = OrderedDict()
MAX_CACHE_SIZE = 50_000


def remove_duplicates(
    df: pd.DataFrame, 
    id_col: str = "tweet_id", 
    text_col: str = "text", 
    use_memory_cache: bool = True
) -> pd.DataFrame:
    """
    Remove duplicated discussions from DataFrame using tweet IDs and SHA-256 text fingerprinting.
    
    Args:
        df: Input cleaned DataFrame.
        id_col: Column name containing unique tweet ID identifiers.
        text_col: Column name containing discussion text strings.
        use_memory_cache: Whether to cross-reference against bounded memory LRU cache.
        
    Returns:
        Deduplicated subset DataFrame containing strictly novel discussions.
    """
    if df is None or df.empty:
        return df if df is not None else pd.DataFrame()
        
    initial_len = len(df)
    logger.debug("Running deduplication across %d records...", initial_len)
    
    # Step 1: Drop duplicate IDs within the immediate dataset batch
    if id_col in df.columns:
        df = df.drop_duplicates(subset=[id_col], keep="first")
        
    # Step 2: Compute SHA-256 text hashes to drop replicated bot spam messages
    if text_col in df.columns:
        df = df.copy()
        df["_content_hash"] = df[text_col].apply(hash_text)
        
        # Drop duplicates within current batch by text hash
        df = df.drop_duplicates(subset=["_content_hash"], keep="first")
        
        if use_memory_cache:
            novel_mask = []
            for h in df["_content_hash"]:
                if h in _HASH_CACHE:
                    novel_mask.append(False)
                else:
                    novel_mask.append(True)
                    _HASH_CACHE[h] = True
                    # Enforce bounded cache memory cap (FIFO evict oldest entries)
                    if len(_HASH_CACHE) > MAX_CACHE_SIZE:
                        _HASH_CACHE.popitem(last=False)
            df = df[novel_mask]
            
        df = df.drop(columns=["_content_hash"]).reset_index(drop=True)
        
    removed_count = initial_len - len(df)
    logger.info("Deduplication complete: retained %d unique rows (%d duplicates discarded)",
                len(df), removed_count)
    return df
