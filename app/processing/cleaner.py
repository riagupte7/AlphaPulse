"""
Data Cleaner for AlphaPulse.

Provides vectorized regular expression cleaning functions to remove promotional URLs,
bot handles, and formatting noise from discussion strings and DataFrames.
"""

import re
import html
import pandas as pd
from typing import Any, Union

from app.utils.logger import get_logger

logger = get_logger(__name__)

# Pre-compiled regular expressions at module level to optimize scanning loops
URL_PATTERN = re.compile(r"https?://\S+|t\.co/\S+")
HANDLE_PATTERN = re.compile(r"@\w+")
WHITESPACE_PATTERN = re.compile(r"\s+")


def clean_text(text: Union[str, Any]) -> str:
    """
    Clean raw discussion string by unescaping HTML entities and stripping URLs and usernames.
    
    Args:
        text: Raw text string harvested from social feeds.
        
    Returns:
        Sanitized plaintext string.
    """
    if not isinstance(text, str) or not text:
        return ""
        
    # Unescape HTML entities (e.g. &amp; -> &)
    cleaned = html.unescape(text)
    
    # Remove URLs and hyperlinks
    cleaned = URL_PATTERN.sub(" ", cleaned)
    
    # Remove user mentions / handles
    cleaned = HANDLE_PATTERN.sub(" ", cleaned)
    
    # Normalize redundant consecutive whitespace
    cleaned = WHITESPACE_PATTERN.sub(" ", cleaned).strip()
    return cleaned


def clean_dataframe(df: pd.DataFrame, text_col: str = "text") -> pd.DataFrame:
    """
    Apply regex sanitization across a DataFrame text column and drop empty entries.
    
    Args:
        df: Input raw analytical DataFrame.
        text_col: Target text column identifier to scrub.
        
    Returns:
        Cleaned DataFrame copy with empty text rows dropped.
    """
    if df is None or df.empty or text_col not in df.columns:
        logger.warning("clean_dataframe received empty DataFrame or missing column '%s'", text_col)
        return df if df is not None else pd.DataFrame()
        
    logger.debug("Cleaning text column '%s' across %d rows...", text_col, len(df))
    cleaned_df = df.copy()
    cleaned_df[text_col] = cleaned_df[text_col].apply(clean_text)
    
    # Filter out empty strings or rows reduced to negligible noise (< 3 chars)
    valid_mask = cleaned_df[text_col].str.len() >= 3
    result_df = cleaned_df[valid_mask].reset_index(drop=True)
    
    removed_count = len(df) - len(result_df)
    logger.info("DataFrame text cleaning completed: retained %d rows (%d empty removed)", 
                len(result_df), removed_count)
    return result_df
