"""
Quantitative Analysis package initialization.

Exports TF-IDF feature extraction, Indian finance lexicon scoring, composite sentiment evaluation, 
quantitative signal generation, overarching Market Sentiment Index (MSI), and stock-wise analytics functions.
"""

from app.analysis.tfidf import fit_tfidf_vectorizer, extract_top_keywords
from app.analysis.finance_dictionary import score_lexicon_valence, score_dataframe, FINANCE_LEXICON
from app.analysis.sentiment import compute_composite_sentiment
from app.analysis.signal_generator import (
    generate_signals,
    generate_market_sentiment_index,
    generate_stock_analytics,
    DEFAULT_THRESHOLDS,
)

__all__ = [
    "fit_tfidf_vectorizer",
    "extract_top_keywords",
    "score_lexicon_valence",
    "score_dataframe",
    "FINANCE_LEXICON",
    "compute_composite_sentiment",
    "generate_signals",
    "generate_market_sentiment_index",
    "generate_stock_analytics",
    "DEFAULT_THRESHOLDS",
]
