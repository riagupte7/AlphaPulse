"""
Text Normalizer for Indian stock market social discussions.

Standardizes disparate Indian equity ticker symbols (e.g., $RELIANCE.NS -> EQUITY:NSE:RELIANCE)
and translates trading emojis into explicit vocabulary text tokens.
"""

import re
import pandas as pd
from typing import Dict

from app.utils.logger import get_logger

logger = get_logger(__name__)

# Domain mapping dictionary for common Indian equities and indices
TICKER_MAP: Dict[str, str] = {
    "$RELIANCE": "EQUITY:NSE:RELIANCE",
    "#RELIANCE": "EQUITY:NSE:RELIANCE",
    "$TCS": "EQUITY:NSE:TCS",
    "#TCS": "EQUITY:NSE:TCS",
    "$INFY": "EQUITY:NSE:INFY",
    "#INFY": "EQUITY:NSE:INFY",
    "$HDFCBANK": "EQUITY:NSE:HDFCBANK",
    "#HDFCBANK": "EQUITY:NSE:HDFCBANK",
    "#NIFTY50": "INDEX:NSE:NIFTY50",
    "$NIFTY50": "INDEX:NSE:NIFTY50",
    "#BANKNIFTY": "INDEX:NSE:BANKNIFTY",
    "$BANKNIFTY": "INDEX:NSE:BANKNIFTY",
}

# Emoji translation mapping to transform visual graphics into readable tokens
EMOJI_MAP: Dict[str, str] = {
    "🚀": " _EMOJI_BULLISH_ ",
    "📈": " _EMOJI_BULLISH_ ",
    "🔥": " _EMOJI_BULLISH_ ",
    "💚": " _EMOJI_BULLISH_ ",
    "🐂": " _EMOJI_BULLISH_ ",
    "🐻": " _EMOJI_BEARISH_ ",
    "📉": " _EMOJI_BEARISH_ ",
    "🩸": " _EMOJI_BEARISH_ ",
    "💔": " _EMOJI_BEARISH_ ",
}


def normalize_text(text: str) -> str:
    """
    Normalize trading discussions by converting vernacular tickers and emoji symbols.
    
    Args:
        text: Cleansed discussion text string.
        
    Returns:
        Normalized string ready for TF-IDF extraction and lexicon scoring.
    """
    if not isinstance(text, str) or not text:
        return ""
        
    norm_text = text
    
    # Translate trading emojis into text modifiers
    for emoji_char, token in EMOJI_MAP.items():
        if emoji_char in norm_text:
            norm_text = norm_text.replace(emoji_char, token)
            
    # Normalize common uppercase ticker variations
    for raw_ticker, std_tag in TICKER_MAP.items():
        # Case-insensitive replacement of known ticker slang
        norm_text = re.sub(re.escape(raw_ticker), std_tag, norm_text, flags=re.IGNORECASE)
        
    # Collapse repetitive identical tokens (e.g. 🚀🚀🚀 -> single token)
    norm_text = re.sub(r"(_EMOJI_BULLISH_\s*)+", "_EMOJI_BULLISH_ ", norm_text)
    norm_text = re.sub(r"(_EMOJI_BEARISH_\s*)+", "_EMOJI_BEARISH_ ", norm_text)
    
    return norm_text.strip()


def normalize_dataframe(df: pd.DataFrame, text_col: str = "text") -> pd.DataFrame:
    """
    Apply ticker and emoji text normalization across DataFrame discussion records.
    
    Args:
        df: Cleaned and deduplicated DataFrame.
        text_col: Target text column identifier.
        
    Returns:
        DataFrame copy with normalized text expressions.
    """
    if df is None or df.empty or text_col not in df.columns:
        return df if df is not None else pd.DataFrame()
        
    logger.debug("Normalizing tickers and emojis in column '%s'", text_col)
    result_df = df.copy()
    result_df[text_col] = result_df[text_col].apply(normalize_text)
    return result_df
