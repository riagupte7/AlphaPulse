"""
Quantitative Feature Engineering module for AlphaPulse.

Computes analytical predictors including word length metrics and logarithmic
social engagement velocity indices from raw interaction counts.
"""

import numpy as np
import pandas as pd

from app.utils.logger import get_logger

logger = get_logger(__name__)


def add_features(df: pd.DataFrame, text_col: str = "text") -> pd.DataFrame:
    """
    Enrich DataFrame with computed quantitative predictor features:
    - word_count: Number of whitespace-separated lexical terms in text.
    - engagement_score: Logarithmic weighted interaction index: log1p(likes + 3*retweets + 2*replies).
    
    Args:
        df: Normalized input market DataFrame.
        text_col: Column containing discussion strings.
        
    Returns:
        Enriched DataFrame with added numeric columns.
    """
    if df is None or df.empty:
        return df if df is not None else pd.DataFrame()
        
    logger.debug("Computing quantitative features across %d rows...", len(df))
    enriched_df = df.copy()
    
    # Compute lexical word counts
    if text_col in enriched_df.columns:
        enriched_df["word_count"] = enriched_df[text_col].astype(str).str.split().str.len().fillna(0).astype(int)
    else:
        enriched_df["word_count"] = 0
        
    # Extract engagement counts with safe zero defaults
    likes = pd.to_numeric(enriched_df.get("likes", 0), errors="coerce").fillna(0)
    retweets = pd.to_numeric(enriched_df.get("retweets", 0), errors="coerce").fillna(0)
    replies = pd.to_numeric(enriched_df.get("replies", 0), errors="coerce").fillna(0)
    
    # Calculate weighted linear interaction velocity
    # Retweets and replies denote stronger consensus amplification than simple likes
    raw_engagement = likes + (3.0 * retweets) + (2.0 * replies)
    
    # Apply natural log transformation log(1 + x) to moderate high-virality outlier skew
    enriched_df["engagement_score"] = np.log1p(raw_engagement).round(4)
    
    logger.info("Feature engineering complete: added 'word_count' and 'engagement_score'")
    return enriched_df
