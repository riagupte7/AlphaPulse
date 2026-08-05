"""
TF-IDF Feature Extraction module for AlphaPulse.

Treats TF-IDF strictly as a feature matrix vectorizer to identify prominent keywords
and domain terms in discussion streams rather than evaluating sentiment polarity.
"""

import pandas as pd
from typing import List, Any
from sklearn.feature_extraction.text import TfidfVectorizer

from app.utils.logger import get_logger

logger = get_logger(__name__)

# Standard domain stop words to filter out trivial chat grammar
DOMAIN_STOP_WORDS = [
    "the", "is", "in", "at", "of", "on", "and", "a", "to", "for", "with", 
    "by", "today", "now", "seen", "very", "this", "that", "are", "have", "been"
]


def fit_tfidf_vectorizer(text_series: pd.Series, max_features: int = 500) -> TfidfVectorizer:
    """
    Train a scikit-learn TF-IDF vocabulary vectorizer over discussion strings.
    
    Args:
        text_series: Pandas Series containing normalized discussion text.
        max_features: Maximum vocabulary vocabulary matrix ceiling.
        
    Returns:
        Fitted TfidfVectorizer instance.
    """
    logger.debug("Fitting TF-IDF vocabulary vectorizer (max_features=%d)...", max_features)
    vectorizer = TfidfVectorizer(
        max_features=max_features,
        stop_words=DOMAIN_STOP_WORDS,
        ngram_range=(1, 2),
        min_df=1
    )
    # Ensure all items are string representations
    clean_texts = text_series.fillna("").astype(str).tolist()
    vectorizer.fit(clean_texts)
    return vectorizer


def extract_top_keywords(df: pd.DataFrame, text_col: str = "text", top_n: int = 3) -> pd.DataFrame:
    """
    Extract high-weight vocabulary terms per record using TF-IDF matrix transformations.
    Identifies topic focus (e.g. 'breakout volume', 'option chain') without assigning polarity.
    
    Args:
        df: Input normalized DataFrame.
        text_col: Target column containing discussion text.
        top_n: Number of prominent terms to extract per discussion.
        
    Returns:
        DataFrame enriched with 'extracted_keywords' column.
    """
    if df is None or df.empty or text_col not in df.columns:
        return df if df is not None else pd.DataFrame()
        
    logger.debug("Extracting top %d keywords per discussion record using TF-IDF...", top_n)
    enriched_df = df.copy()
    texts = enriched_df[text_col].fillna("").astype(str)
    
    # Fit vectorizer on current batch corpus
    vectorizer = fit_tfidf_vectorizer(texts)
    feature_names = vectorizer.get_feature_names_out()
    tfidf_matrix = vectorizer.transform(texts.tolist())
    
    extracted_tags: List[str] = []
    for i in range(tfidf_matrix.shape[0]):
        row = tfidf_matrix.getrow(i).toarray().flatten()
        if row.sum() == 0:
            extracted_tags.append("")
            continue
            
        # Locate indices of highest weighted vocabulary terms
        top_indices = row.argsort()[-top_n:][::-1]
        top_terms = [feature_names[idx] for idx in top_indices if row[idx] > 0]
        extracted_tags.append(", ".join(top_terms))
        
    enriched_df["extracted_keywords"] = extracted_tags
    logger.info("TF-IDF feature extraction complete: appended 'extracted_keywords' column")
    return enriched_df
