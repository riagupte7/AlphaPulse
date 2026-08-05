"""
Composite Sentiment Engine for AlphaPulse.

Derives sentiment by synthesizing rule-based Indian trading Finance Dictionary valuations (80% primary weight)
with extracted TF-IDF keyword modifier scores (20% secondary weight), scaled by social engagement multipliers.
"""

import numpy as np
import pandas as pd

from app.analysis.finance_dictionary import score_dataframe, score_lexicon_valence
from app.analysis.tfidf import extract_top_keywords
from app.utils.logger import get_logger

logger = get_logger(__name__)


def compute_composite_sentiment(df: pd.DataFrame, text_col: str = "text") -> pd.DataFrame:
    """
    Execute composite sentiment evaluation pipeline across discussion records:
    1. Extract TF-IDF feature keywords (descriptive domain vocabulary).
    2. Compute primary rule-based Indian trading Finance Dictionary valence (80% weight).
    3. Compute secondary TF-IDF vocabulary polarity score (20% weight).
    4. Blend scores and scale via logarithmic social engagement multipliers.
    5. Assign accurate directional sentiment labels.
    
    Args:
        df: Enriched analytical DataFrame containing discussion strings and features.
        text_col: Name of column containing normalized discussion strings.
        
    Returns:
        DataFrame enriched with 'lexicon_score', 'tfidf_score', 'engagement_multiplier', 
        'composite_score', and 'sentiment_label'.
    """
    if df is None or df.empty:
        logger.warning("compute_composite_sentiment received empty DataFrame")
        return df if df is not None else pd.DataFrame()
        
    logger.info("Executing Composite Sentiment Engine pipeline across %d records...", len(df))
    result_df = df.copy()
    
    # Step 1: Append descriptive TF-IDF keywords
    result_df = extract_top_keywords(result_df, text_col=text_col)
    
    # Step 2: Compute Primary Finance Lexicon domain valence
    result_df["lexicon_score"] = score_dataframe(result_df, text_col=text_col)
    
    # Step 3: Compute Secondary TF-IDF modifier score by evaluating valence of prominent extracted keywords
    if "extracted_keywords" in result_df.columns:
        result_df["tfidf_score"] = result_df["extracted_keywords"].fillna("").apply(score_lexicon_valence)
    else:
        result_df["tfidf_score"] = 0.0
        
    # Step 4: Combine Primary Lexicon (80%) and Secondary TF-IDF modifier (20%)
    # RECOMMENDED WEIGHTING: Lexicon = 80%, TF-IDF = 20% as justified by engineering audit.
    base_sentiment = (0.80 * result_df["lexicon_score"]) + (0.20 * result_df["tfidf_score"])
    
    # Step 5: Calculate Engagement Multiplier from interaction velocity
    # Amplifies sentiment intensity for viral messages endorsed by active trading desks
    engagement = pd.to_numeric(result_df.get("engagement_score", 0.0), errors="coerce").fillna(0.0)
    result_df["engagement_multiplier"] = (1.0 + (engagement / 20.0)).clip(1.0, 1.5).round(3)
    
    # Step 6: Derive final Composite Sentiment Score bounded within [-1.0, +1.0]
    raw_composite = base_sentiment * result_df["engagement_multiplier"]
    result_df["composite_score"] = np.clip(raw_composite, -1.0, 1.0).round(4)
    
    # Step 7: Assign descriptive row-level categorical labels using balanced thresholds
    conditions = [
        result_df["composite_score"] > 0.08,
        result_df["composite_score"] < -0.08
    ]
    labels = ["BULLISH", "BEARISH"]
    result_df["sentiment_label"] = np.select(conditions, labels, default="NEUTRAL")
    
    bull_count = (result_df["sentiment_label"] == "BULLISH").sum()
    bear_count = (result_df["sentiment_label"] == "BEARISH").sum()
    neut_count = (result_df["sentiment_label"] == "NEUTRAL").sum()
    logger.info("Composite Sentiment scoring complete: Bullish=%d | Bearish=%d | Neutral=%d",
                bull_count, bear_count, neut_count)
                
    return result_df
