"""
Processing package initialization.
Exports data hygiene cleaners, stream deduplication, normalizers, and quantitative feature engineering functions.
"""

from app.processing.cleaner import clean_text, clean_dataframe
from app.processing.deduplicator import remove_duplicates
from app.processing.normalizer import normalize_text, normalize_dataframe
from app.processing.feature_engineering import add_features

__all__ = [
    "clean_text",
    "clean_dataframe",
    "remove_duplicates",
    "normalize_text",
    "normalize_dataframe",
    "add_features",
]
