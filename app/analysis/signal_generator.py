"""
Quantitative Signal Generator & Market Intelligence Aggregator for AlphaPulse.

Evaluates datasets using engagement-weighted averages, calculates statistical consensus confidence,
applies configurable trading stance thresholds (STRONG BUY to STRONG SELL), and calculates both an
overall Market Sentiment Index (MSI) and stock-level analytics.
"""

import re
import numpy as np
import pandas as pd
from typing import List, Dict, Any, Optional

from app.utils.logger import get_logger
from app.utils.helpers import get_ist_now

logger = get_logger(__name__)

# Configurable trading recommendation signal thresholds (avoids hardcoded magic numbers)
DEFAULT_THRESHOLDS: Dict[str, float] = {
    "STRONG_BUY": 0.30,
    "BUY": 0.08,
    "SELL": -0.08,
    "STRONG_SELL": -0.30
}

# Standard Indian stock tickers for automated detection and stock-wise aggregation
KNOWN_TICKERS = [
    "RELIANCE", "TCS", "INFY", "HDFCBANK", "ICICIBANK", "SBIN", "BHARTIARTL", 
    "ITC", "LT", "HINDUNILVR", "AXISBANK", "KOTAKBANK", "MARUTI", "TATAMOTORS",
    "NIFTY50", "BANKNIFTY", "SENSEX", "NIFTY", "BANKNIFTY"
]


def _calculate_group_confidence(scores: np.ndarray, weights: np.ndarray, total_volume: int) -> float:
    """
    Calculate statistical confidence (0.0 to 100.0) based on sample size, internal agreement ratio,
    interaction volume, and inverse variance. High polarity agreement yields high confidence; 
    split conflicting opinions yield low confidence.
    """
    if total_volume == 0 or len(scores) == 0:
        return 0.0

    # Classify polarity agreement across discussion samples
    bull_count = np.sum(scores > DEFAULT_THRESHOLDS["BUY"])
    bear_count = np.sum(scores < DEFAULT_THRESHOLDS["SELL"])
    directional_count = bull_count + bear_count

    if directional_count > 0:
        # Agreement ratio measures consensus intensity (e.g. 80 vs 20 -> 0.60 agreement)
        agreement_ratio = abs(bull_count - bear_count) / float(directional_count)
    else:
        # If all records are perfectly neutral, agreement on neutrality is moderate
        agreement_ratio = 0.50

    # Calculate standard deviation (variance) across sentiment scores
    std_dev = float(np.std(scores)) if len(scores) > 1 else 0.15
    variance_penalty = min(1.0, 2.0 * std_dev)

    # Calculate average social interaction magnitude bonus
    avg_weight = float(np.mean(weights)) if len(weights) > 0 else 1.0
    engagement_bonus = min(15.0, np.log1p(avg_weight) * 3.0)
    
    # Sample size volume bonus
    volume_bonus = min(20.0, (total_volume / 2.0))

    # Composite confidence synthesis
    conf = (agreement_ratio * 50.0) + ((1.0 - variance_penalty) * 25.0) + volume_bonus + engagement_bonus
    return max(0.0, min(100.0, round(conf, 1)))


def _evaluate_trading_signal(avg_score: float, thresholds: Optional[Dict[str, float]] = None) -> str:
    """
    Map numerical weighted sentiment scores to explicit quantitative trading signal recommendations
    using configurable threshold parameters.
    """
    t = thresholds or DEFAULT_THRESHOLDS
    if avg_score >= t["STRONG_BUY"]:
        return "STRONG BUY"
    elif avg_score >= t["BUY"]:
        return "BUY"
    elif avg_score <= t["STRONG_SELL"]:
        return "STRONG SELL"
    elif avg_score <= t["SELL"]:
        return "SELL"
    else:
        return "NEUTRAL"


def generate_signals(df: pd.DataFrame, query_col: str = "query", thresholds: Optional[Dict[str, float]] = None) -> List[Dict[str, Any]]:
    """
    Generate quantitative market signals and statistical confidence ratings across monitored search queries
    using engagement-weighted sentiment averaging.
    
    Args:
        df: Scored analytical DataFrame containing 'composite_score' and engagement counts.
        query_col: Column containing stock symbols or target search queries.
        thresholds: Configurable threshold boundary mapping.
        
    Returns:
        List of structured signal dictionaries containing ticker/query, signal recommendation,
        confidence percentage, engagement-weighted sentiment, and discussion volume.
    """
    if df is None or df.empty or query_col not in df.columns or "composite_score" not in df.columns:
        logger.warning("generate_signals received insufficient columns or empty DataFrame")
        return []

    logger.info("Generating quantitative trading signals via engagement-weighted aggregation...")
    signals: List[Dict[str, Any]] = []
    timestamp = get_ist_now()
    t = thresholds or DEFAULT_THRESHOLDS

    # Derive interaction weighting vector per discussion
    likes = pd.to_numeric(df.get("likes", 0), errors="coerce").fillna(0)
    reposts = pd.to_numeric(df.get("retweets", 0), errors="coerce").fillna(0)
    replies = pd.to_numeric(df.get("replies", 0), errors="coerce").fillna(0)
    views = pd.to_numeric(df.get("views", 0), errors="coerce").fillna(0)
    
    # Highly engaged tweets carry proportionally larger influence in aggregate sentiment
    df["_eng_weight"] = 1.0 + np.log1p(likes + (3.0 * reposts) + (2.0 * replies) + (0.05 * views))

    grouped = df.groupby(query_col)
    
    for symbol, group in grouped:
        volume = len(group)
        scores = group["composite_score"].to_numpy(dtype=float)
        weights = group["_eng_weight"].to_numpy(dtype=float)

        # Engagement-weighted moving average
        weighted_avg = float(np.sum(scores * weights) / np.sum(weights)) if np.sum(weights) > 0 else 0.0
        weighted_avg = round(max(-1.0, min(1.0, weighted_avg)), 3)

        signal_stance = _evaluate_trading_signal(weighted_avg, thresholds=t)
        conf_pct = _calculate_group_confidence(scores, weights, volume)

        signals.append({
            "ticker": str(symbol),
            "signal": signal_stance,
            "confidence_pct": conf_pct,
            "average_sentiment": weighted_avg,
            "discussion_volume": volume,
            "timestamp": timestamp
        })

    if "_eng_weight" in df.columns:
        df.drop(columns=["_eng_weight"], inplace=True, errors="ignore")

    logger.info("Generated %d engagement-weighted trading signals successfully", len(signals))
    return signals


def generate_market_sentiment_index(df: pd.DataFrame) -> Dict[str, Any]:
    """
    Calculate the overall Market Sentiment Index (MSI) across the entire ingested discussion dataset.
    Returns a headline market score (-100 to +100), descriptive Market Mood, and aggregate confidence.
    """
    if df is None or df.empty or "composite_score" not in df.columns:
        return {
            "msi": 0.0,
            "market_mood": "Neutral ➖",
            "confidence_pct": 0.0,
            "total_discussions": 0
        }

    scores = df["composite_score"].to_numpy(dtype=float)
    likes = pd.to_numeric(df.get("likes", 0), errors="coerce").fillna(0).to_numpy(dtype=float)
    reposts = pd.to_numeric(df.get("retweets", 0), errors="coerce").fillna(0).to_numpy(dtype=float)
    replies = pd.to_numeric(df.get("replies", 0), errors="coerce").fillna(0).to_numpy(dtype=float)
    weights = 1.0 + np.log1p(likes + (3.0 * reposts) + (2.0 * replies))

    weighted_mean = float(np.sum(scores * weights) / np.sum(weights)) if np.sum(weights) > 0 else 0.0
    msi_score = max(-100.0, min(100.0, round(weighted_mean * 100.0, 1)))

    # Evaluate overarching Market Mood description
    if msi_score >= 35.0:
        mood = "Extremely Bullish 🚀"
    elif msi_score >= 8.0:
        mood = "Bullish 📈"
    elif msi_score <= -35.0:
        mood = "Extremely Bearish 🩸"
    elif msi_score <= -8.0:
        mood = "Bearish 📉"
    else:
        mood = "Neutral ➖"

    conf = _calculate_group_confidence(scores, weights, len(df))

    return {
        "msi": msi_score,
        "market_mood": mood,
        "confidence_pct": conf,
        "total_discussions": len(df)
    }


def generate_stock_analytics(df: pd.DataFrame, thresholds: Optional[Dict[str, float]] = None) -> Dict[str, Any]:
    """
    Perform stock-wise sentiment aggregation by automatically detecting Indian equity tickers
    from query tags and text mentions. Produces Top Bullish and Top Bearish rankings.
    """
    if df is None or df.empty:
        return {"top_bullish": [], "top_bearish": [], "stock_table": []}

    t = thresholds or DEFAULT_THRESHOLDS
    stock_records: Dict[str, List[float]] = {}
    stock_weights: Dict[str, List[float]] = {}
    
    likes = pd.to_numeric(df.get("likes", 0), errors="coerce").fillna(0).tolist()
    reposts = pd.to_numeric(df.get("retweets", 0), errors="coerce").fillna(0).tolist()
    scores = pd.to_numeric(df.get("composite_score", 0.0), errors="coerce").fillna(0.0).tolist()
    queries = df.get("query", pd.Series([""] * len(df))).astype(str).tolist()
    texts = df.get("text", pd.Series([""] * len(df))).astype(str).tolist()

    for idx, score in enumerate(scores):
        weight = 1.0 + np.log1p(likes[idx] + (3.0 * reposts[idx]))
        query_str = queries[idx].upper().replace("$", "").replace("#", "")
        text_str = texts[idx].upper()
        
        matched = set()
        # First assign to query symbol if it matches known tickers
        for ticker in KNOWN_TICKERS:
            if ticker == query_str or f"${ticker}" in query_str or f"#{ticker}" in query_str:
                matched.add(ticker)
            elif re.search(r"\b" + re.escape(ticker) + r"\b", text_str):
                matched.add(ticker)
                
        if not matched and len(query_str) >= 3 and query_str not in ("NIFTY50", "ALL TARGET QUERIES"):
            matched.add(query_str)

        for m_ticker in matched:
            stock_records.setdefault(m_ticker, []).append(score)
            stock_weights.setdefault(m_ticker, []).append(weight)

    stock_list: List[Dict[str, Any]] = []
    for ticker, s_list in stock_records.items():
        s_arr = np.array(s_list, dtype=float)
        w_arr = np.array(stock_weights[ticker], dtype=float)
        vol = len(s_arr)
        avg_s = float(np.sum(s_arr * w_arr) / np.sum(w_arr)) if np.sum(w_arr) > 0 else 0.0
        avg_s = round(max(-1.0, min(1.0, avg_s)), 3)
        conf = _calculate_group_confidence(s_arr, w_arr, vol)
        sig = _evaluate_trading_signal(avg_s, thresholds=t)

        stock_list.append({
            "ticker": ticker,
            "mention_count": vol,
            "average_sentiment": avg_s,
            "confidence_pct": conf,
            "signal": sig
        })

    # Sort rankings for dashboard rendering
    sorted_stocks = sorted(stock_list, key=lambda x: x["average_sentiment"], reverse=True)
    top_bullish = [s for s in sorted_stocks if s["average_sentiment"] >= t["BUY"]][:5]
    top_bearish = [s for s in sorted_stocks if s["average_sentiment"] <= t["SELL"]][::-1][:5]

    return {
        "top_bullish": top_bullish,
        "top_bearish": top_bearish,
        "stock_table": sorted_stocks
    }
