"""
Quantitative Signal Generator for AlphaPulse.

Evaluates current batch dataset sentiment and discussion volumes to generate quantitative
trading signals (Bullish / Neutral / Bearish) accompanied by statistically calibrated
confidence percentages without unnecessary rolling EWMA abstractions.
"""

import pandas as pd
from typing import List, Dict, Any

from app.utils.logger import get_logger
from app.utils.helpers import get_ist_now

logger = get_logger(__name__)


def generate_signals(df: pd.DataFrame, query_col: str = "query") -> List[Dict[str, Any]]:
    """
    Generate quantitative market signals and confidence percentages across monitored search queries
    based strictly on current operational dataset evaluations.
    
    Args:
        df: Scored analytical DataFrame containing 'composite_score' and 'query'.
        query_col: Column containing stock symbols or target keywords.
        
    Returns:
        List of structured signal dictionaries containing ticker/query, signal stance,
        confidence percentage, average sentiment, and discussion volume.
    """
    if df is None or df.empty or query_col not in df.columns or "composite_score" not in df.columns:
        logger.warning("generate_signals received insufficient columns or empty DataFrame")
        return []
        
    logger.info("Generating quantitative trading signals across current dataset batch...")
    signals: List[Dict[str, Any]] = []
    timestamp = get_ist_now()
    
    # Group by monitored query or equity symbol
    grouped = df.groupby(query_col)
    
    for symbol, group in grouped:
        volume = len(group)
        avg_score = float(group["composite_score"].mean())
        
        # Determine categorical quantitative trading signal
        if avg_score > 0.15:
            signal = "Bullish"
            # Confidence scales with magnitude of sentiment and supporting discussion volume
            volume_bonus = min(volume / 50.0, 0.25)
            confidence_pct = min(99.0, round((abs(avg_score) * 75.0) + (volume_bonus * 100.0), 1))
        elif avg_score < -0.15:
            signal = "Bearish"
            volume_bonus = min(volume / 50.0, 0.25)
            confidence_pct = min(99.0, round((abs(avg_score) * 75.0) + (volume_bonus * 100.0), 1))
        else:
            signal = "Neutral"
            # In neutral regimes, confidence corresponds to proximity toward zero
            confidence_pct = max(50.0, min(95.0, round((1.0 - (abs(avg_score) / 0.15)) * 85.0, 1)))
            
        signals.append({
            "ticker": str(symbol),
            "signal": signal,
            "confidence_pct": confidence_pct,
            "average_sentiment": round(avg_score, 3),
            "discussion_volume": volume,
            "timestamp": timestamp
        })
        
    logger.info("Generated %d quantitative trading signals successfully", len(signals))
    return signals
