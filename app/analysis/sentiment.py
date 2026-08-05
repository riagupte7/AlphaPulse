"""
Composite Sentiment Engine for AlphaPulse.

Derives final sentiment exclusively from Finance Dictionary scoring scaled by social
engagement multipliers. Eliminates unlabelled supervised ML classifiers while leveraging
TF-IDF strictly for descriptive keyword extraction.
"""

import numpy as np
import pandas as pd

from app.analysis.finance_dictionary import score_dataframe
from app.analysis.tfidf import extract_top_keywords
from app.utils.logger import get_logger

logger = get_logger(__name__)


def compute_composite_sentiment(df: pd.DataFrame, text_col: str = "text") -> pd.DataFrame:
    """
    Execute composite sentiment evaluation pipeline across discussion records:
    1. Extract TF-IDF feature keywords (descriptive importance, no polarity).
    2. Compute rule-based Indian trading Finance Dictionary valence score.
    3. Apply engagement multiplier derived from engagement_score (formerly confidence math).
    4. Derive composite sentiment score [-1.0, +1.0] and categorical label.
    
    Args:
        df: Enriched analytical DataFrame containing 'engagement_score'.
        text_col: Name of column containing normalized discussion strings.
        
    Returns:
        DataFrame enriched with 'lexicon_score', 'engagement_multiplier', 
        'composite_score', and 'sentiment_label'.
    """
    if df is None or df.empty:
        logger.warning("compute_composite_sentiment received empty DataFrame")
        return df if df is not None else pd.DataFrame()
        
    logger.info("Executing Composite Sentiment Engine pipeline across %d records...", len(df))
    result_df = df.copy()
    
    # Step 1: Append descriptive TF-IDF keywords
    result_df = extract_top_keywords(result_df, text_col=text_col)
    
    # Step 2: Compute Finance Dictionary domain valence
    result_df["lexicon_score"] = score_dataframe(result_df, text_col=text_col)
    
    # Step 3: Compute Engagement Multiplier (merging historical confidence math)
    # Highly viral tweets from verified quant desks carry amplified weight
    engagement = pd.to_numeric(result_df.get("engagement_score", 0.0), errors="coerce").fillna(0.0)
    # Multiplier scales smoothly from 1.0 (zero interactions) up to 1.5 (high virality)
    result_df["engagement_multiplier"] = (1.0 + (engagement / 20.0)).clip(1.0, 1.5).round(3)
    
    # Step 4: Calculate final Composite Sentiment Score bounded within [-1.0, 1.0]
    raw_composite = result_df["lexicon_score"] * result_df["engagement_multiplier"]
    result_df["composite_score"] = np.clip(raw_composite, -1.0, 1.0).round(4)
    
    # Assign clear categorical labels based on numerical score thresholds
    conditions = [
        result_df["composite_score"] > 0.15,
        result_df["composite_score"] < -0.15
    ]
    labels = ["BULLISH", "BEARISH"]
    result_df["sentiment_label"] = np.select(conditions, labels, default="NEUTRAL")
    
    bull_count = (result_df["sentiment_label"] == "BULLISH").sum()
    bear_count = (result_df["sentiment_label"] == "BEARISH").sum()
    neut_count = (result_df["sentiment_label"] == "NEUTRAL").sum()
    logger.info("Composite Sentiment scoring finished: Bullish=%d | Bearish=%d | Neutral=%d",
                bull_count, bear_count, neut_count)
                
    return result_df
