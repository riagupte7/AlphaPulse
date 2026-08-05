"""
Rule-based Indian stock market financial lexicon and valence evaluation module.

Assigns domain valence scores to specialized trading vocabulary (e.g., upper circuit,
long unwinding, trapped bulls) where standard General English sentiment analyzers fail.
"""

import re
import pandas as pd
from typing import Dict

from app.utils.logger import get_logger

logger = get_logger(__name__)

# Specialized Indian trading lexicon with calibrated valence weights (-1.0 to +1.0)
FINANCE_LEXICON: Dict[str, float] = {
    # Strong Bullish terms and idioms
    "upper circuit": 0.95,
    "massive breakout": 0.90,
    "volume breakout": 0.85,
    "short covering": 0.80,
    "institutional accumulation": 0.85,
    "bullish momentum": 0.75,
    "bottom formation": 0.70,
    "target unlocked": 0.80,
    "buy signal": 0.75,
    "_EMOJI_BULLISH_": 0.65,
    "upside": 0.50,
    
    # Strong Bearish terms and idioms
    "lower circuit": -0.95,
    "heavy selling": -0.85,
    "bearish breakdown": -0.90,
    "long unwinding": -0.80,
    "trapped bulls": -0.85,
    "support breached": -0.80,
    "bearish crossover": -0.75,
    "sell signal": -0.75,
    "_EMOJI_BEARISH_": -0.65,
    "downside": -0.50,
    "caution advised": -0.40,
}


def score_lexicon_valence(text: str) -> float:
    """
    Calculate normalized domain valence score (-1.0 to +1.0) by aggregating matched trading phrases.
    
    Args:
        text: Normalized discussion text string.
        
    Returns:
        Floating point valence score bounded between -1.0 (strongly bearish) and +1.0 (strongly bullish).
    """
    if not isinstance(text, str) or not text:
        return 0.0
        
    total_score = 0.0
    matches_count = 0
    lower_text = text.lower()
    
    for phrase, weight in FINANCE_LEXICON.items():
        # Count occurrences of trading phrase in discussion
        occurrences = len(re.findall(re.escape(phrase.lower()), lower_text))
        if occurrences > 0:
            total_score += weight * occurrences
            matches_count += occurrences
            
    if matches_count == 0:
        return 0.0
        
    # Average score bounded directly within[-1.0, 1.0]
    avg_score = total_score / (matches_count ** 0.8) # Mild decay for repetitive matching
    return max(-1.0, min(1.0, round(avg_score, 4)))


def score_dataframe(df: pd.DataFrame, text_col: str = "text") -> pd.Series:
    """
    Apply financial dictionary valence calculation across all DataFrame rows.
    
    Args:
        df: Input normalized DataFrame.
        text_col: Column containing normalized text strings.
        
    Returns:
        Pandas Series representing domain lexical valence scores.
    """
    if df is None or df.empty or text_col not in df.columns:
        return pd.Series(dtype=float)
        
    logger.debug("Calculating Finance Dictionary valence across %d rows...", len(df))
    scores = df[text_col].apply(score_lexicon_valence)
    return scores
