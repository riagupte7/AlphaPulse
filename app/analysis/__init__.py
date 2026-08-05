"""
Quantitative Analysis package initialization.
Exports TF-IDF feature extraction, Indian finance lexicon scoring, composite sentiment evaluation, and quantitative signal generation functions.
"""

from app.analysis.tfidf import fit_tfidf_vectorizer, extract_top_keywords
from app.analysis.finance_dictionary import score_lexicon_valence, score_dataframe
from app.analysis.sentiment import compute_composite_sentiment
from app.analysis.signal_generator import generate_signals

__all__ = [
    "fit_tfidf_vectorizer",
    "extract_top_keywords",
    "score_lexicon_valence",
    "score_dataframe",
    "compute_composite_sentiment",
    "generate_signals",
]
