"""
Rule-based Indian stock market financial lexicon and valence evaluation module.

Provides an extensive domain dictionary (~200+ terms) covering trading actions, technical chart
patterns, candlesticks, market psychology, derivatives, and Indian equity vocabulary.
Implements whole-word phrase matching, multi-word precedence, and syntactic negation lookback windows.
"""

import re
import pandas as pd
from typing import Dict, List, Tuple

from app.utils.logger import get_logger

logger = get_logger(__name__)

# Specialized Indian trading and quant lexicon with calibrated valence weights (-1.0 to +1.0)
FINANCE_LEXICON: Dict[str, float] = {
    # --- Trading Actions ---
    "strong buy": 0.95,
    "buy signal": 0.80,
    "buy": 0.50,
    "accumulating on dips": 0.75,
    "accumulate": 0.60,
    "going long": 0.70,
    "long": 0.45,
    "strong sell": -0.95,
    "sell signal": -0.80,
    "sell": -0.50,
    "shorting": -0.70,
    "short": -0.45,
    "book profit": -0.30,
    "booking profits": -0.35,
    "profit booking": -0.35,
    "hold": 0.10,
    "holding": 0.10,
    "exit": -0.40,
    "exiting": -0.40,
    "watch": 0.05,
    "avoid": -0.50,
    "scalp": 0.15,
    "swing long": 0.65,
    "swing short": -0.65,
    "swing": 0.20,

    # --- Chart Patterns & Technicals ---
    "strong breakout": 0.90,
    "massive breakout": 0.90,
    "volume breakout": 0.85,
    "range breakout": 0.80,
    "breakout": 0.65,
    "breakdown": -0.75,
    "bearish breakdown": -0.90,
    "support taking": 0.60,
    "support holding": 0.55,
    "support breached": -0.85,
    "support": 0.25,
    "resistance crossing": 0.75,
    "resistance rejection": -0.70,
    "resistance": -0.25,
    "trend reversal": 0.50,
    "double top": -0.75,
    "double bottom": 0.75,
    "ascending triangle": 0.70,
    "descending triangle": -0.70,
    "cup and handle": 0.80,
    "bull flag": 0.75,
    "bear flag": -0.75,
    "flag breakout": 0.75,
    "golden crossover": 0.85,
    "death crossover": -0.85,
    "bearish crossover": -0.75,
    "bullish crossover": 0.75,

    # --- Candlestick Patterns ---
    "bullish engulfing": 0.80,
    "bearish engulfing": -0.80,
    "hammer": 0.60,
    "inverted hammer": 0.55,
    "shooting star": -0.70,
    "doji": 0.00,
    "bullish marubozu": 0.85,
    "bearish marubozu": -0.85,
    "marubozu": 0.40,

    # --- Market Structure & Trailed Levels ---
    "higher high": 0.75,
    "higher low": 0.65,
    "lower high": -0.65,
    "lower low": -0.75,
    "making highs": 0.70,
    "making lows": -0.70,

    # --- Options & Derivatives ---
    "ce buying": 0.70,
    "ce writer trapped": 0.85,
    "call buying": 0.65,
    "call": 0.25,
    "ce": 0.20,
    "pe buying": -0.70,
    "pe writing": 0.75,
    "put buying": -0.65,
    "put": -0.25,
    "pe": -0.20,
    "oi buildup": 0.40,
    "short cover oi": 0.80,
    "long build oi": 0.75,
    "pcr bullish": 0.70,
    "pcr oversold": 0.65,
    "pcr overbought": -0.65,
    "high pcr": 0.50,
    "low pcr": -0.50,
    "iv spike": -0.40,
    "iv crush": 0.30,
    "gamma blast": 0.75,
    "delta positive": 0.60,
    "delta negative": -0.60,
    "theta decay": -0.25,
    "max pain support": 0.50,
    "short covering": 0.80,
    "long unwinding": -0.80,

    # --- Indian Market Specific & Abbreviations ---
    "upper circuit": 0.95,
    "lower circuit": -0.95,
    "gap up": 0.70,
    "gap down": -0.70,
    "fii buying": 0.85,
    "fii inflow": 0.80,
    "fii selling": -0.85,
    "fii outflow": -0.80,
    "dii buying": 0.75,
    "dii supporting": 0.70,
    "dii selling": -0.70,
    "btst": 0.50,
    "stbt": -0.50,
    "ath": 0.75,
    "all time high": 0.80,
    "atl": -0.80,
    "all time low": -0.85,
    "sl hit": -0.65,
    "stoploss hit": -0.70,
    "stoploss": -0.20,
    "sl": -0.15,
    "target hit": 0.85,
    "target unlocked": 0.80,
    "target achieved": 0.85,
    "target": 0.40,
    "cmp": 0.05,
    "expiry rollover": 0.30,
    "expiry": 0.00,
    "weekly expiry": 0.00,
    "monthly expiry": 0.00,
    "nifty": 0.10,
    "banknifty": 0.10,
    "sensex": 0.10,

    # --- Market Psychology & Dynamics ---
    "panic selling": -0.90,
    "panic": -0.75,
    "fear": -0.65,
    "greed": 0.65,
    "euphoria": 0.85,
    "pump": 0.75,
    "dump": -0.85,
    "crash": -0.95,
    "bloodbath": -0.95,
    "correction": -0.50,
    "healthy correction": 0.35,
    "capitulation": -0.85,
    "distribution": -0.70,
    "institutional accumulation": 0.85,
    "accumulation": 0.70,
    "bullish momentum": 0.75,
    "bearish momentum": -0.75,
    "bottom formation": 0.70,
    "upside": 0.50,
    "downside": -0.50,
    "trapped bulls": -0.85,
    "trapped bears": 0.85,
    "caution advised": -0.45,

    # --- Emojis and Normalization Tokens ---
    "_EMOJI_BULLISH_": 0.65,
    "_EMOJI_BEARISH_": -0.65,
}

# Negation and reversal qualifiers that flip the valence of subsequent trading concepts
NEGATION_WORDS = {"not", "no", "never", "failed", "fail", "fails", "avoid", "fake", "without", "reject", "rejected"}

# Pre-sort lexicon phrases by word/token count descending to ensure multi-word expressions
# (e.g. "strong buy", "sl hit") match before short single words (e.g. "buy", "sl").
SORTED_LEXICON: List[Tuple[str, float, re.Pattern]] = []
for _phrase, _weight in sorted(FINANCE_LEXICON.items(), key=lambda x: len(x[0].split()), reverse=True):
    # If term is purely alphanumeric, enforce word boundaries (\b) to avoid substring collisions
    # e.g., prevents matching 'ce' inside 'price' or 'put' inside 'computer'.
    if re.match(r"^[A-Za-z0-9_ ]+$", _phrase):
        _pattern = re.compile(r"\b" + re.escape(_phrase) + r"\b", re.IGNORECASE)
    else:
        _pattern = re.compile(re.escape(_phrase), re.IGNORECASE)
    SORTED_LEXICON.append((_phrase, _weight, _pattern))


def _check_negation_in_lookback(words: List[str], match_start_idx: int) -> bool:
    """
    Check if any negation or reversal modifier occurs within a 3-word lookback window
    preceding a matched dictionary concept.
    
    Args:
        words: Tokenized lowercase word list of the sentence.
        match_start_idx: Word index where the matched concept begins.
        
    Returns:
        True if a negation word is detected in the immediate lookback window.
    """
    start_lookback = max(0, match_start_idx - 3)
    preceding_tokens = words[start_lookback:match_start_idx]
    return any(w in NEGATION_WORDS for w in preceding_tokens)


def score_lexicon_valence(text: str) -> float:
    """
    Calculate domain valence score (-1.0 to +1.0) by evaluating weighted financial phrases,
    multi-word precedence, whole-word boundaries, and syntactic negation lookbacks.
    
    Args:
        text: Normalized discussion text string.
        
    Returns:
        Floating point valence score bounded between -1.0 (strongly bearish) and +1.0 (strongly bullish).
    """
    if not isinstance(text, str) or not text.strip():
        return 0.0

    total_score = 0.0
    matches_count = 0
    lower_text = text.lower()
    words = re.findall(r"\w+", lower_text)
    
    # Keep track of character index intervals already matched by longer multi-word phrases
    # to prevent double-counting component words (e.g. matching "buy" after "strong buy").
    matched_spans: List[Tuple[int, int]] = []

    for phrase, weight, pattern in SORTED_LEXICON:
        for match in pattern.finditer(lower_text):
            start, end = match.span()
            # Check if this match overlaps with a longer previously matched phrase
            if any(s <= start < e or s < end <= e for s, e in matched_spans):
                continue
                
            matched_spans.append((start, end))
            
            # Estimate word index of the match to check for preceding negation tokens
            preceding_text = lower_text[:start]
            word_idx = len(re.findall(r"\w+", preceding_text))
            is_negated = _check_negation_in_lookback(words, word_idx)
            
            effective_weight = (weight * -1.0) if is_negated else weight
            total_score += effective_weight
            matches_count += 1

    if matches_count == 0:
        return 0.0

    # Apply mild dampener for repetitive matching while scaling up high-conviction consensus
    avg_score = total_score / (matches_count ** 0.75)
    return max(-1.0, min(1.0, round(avg_score, 4)))


def score_dataframe(df: pd.DataFrame, text_col: str = "text") -> pd.Series:
    """
    Apply financial lexicon valence calculation across all DataFrame rows.
    
    Args:
        df: Input normalized DataFrame.
        text_col: Column containing normalized text strings.
        
    Returns:
        Pandas Series representing domain lexical valence scores.
    """
    if df is None or df.empty or text_col not in df.columns:
        return pd.Series(dtype=float)

    logger.debug("Calculating Finance Lexicon valence across %d rows (Lexicon size=%d)...", 
                 len(df), len(FINANCE_LEXICON))
    scores = df[text_col].apply(score_lexicon_valence)
    return scores
