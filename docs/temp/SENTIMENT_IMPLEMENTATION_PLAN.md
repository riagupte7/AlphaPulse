# Temporary Sentiment & Signal Engine Improvement Plan

This working document outlines the incremental improvements being applied to AlphaPulse's quantitative analytical layer without modifying scraper, storage, or overall project architecture.

## 1. Finance Lexicon Expansion & Better Matching (`app/analysis/finance_dictionary.py`)
- **Lexicon Expansion:** Expand from ~22 terms to ~200 weighted phrases covering Trading Actions, Chart Patterns, Candlestick Patterns, Market Structure, Options terminology, Indian Market identifiers, and Market Psychology.
- **Whole-Word & Multi-Word Phrase Matching:** Sort lexicon by token count descending to match multi-word expressions (`"strong buy"`, `"bullish engulfing"`, `"upper circuit"`) before unigrams (`"buy"`, `"bullish"`). Use word boundary regex (`\b`) for alphanumeric tokens while gracefully handling symbols/emojis.
- **Negation Handling:** Inspect a 3-word lookback window preceding any dictionary match for negation modifiers (`not`, `no`, `never`, `failed`, `avoid`, `fake`, `without`). If a negation modifier is found, invert the matched weight (`weight * -1.0`).

## 2. TF-IDF Integration & Hybrid Scoring (`app/analysis/tfidf.py` & `app/analysis/sentiment.py`)
- **Secondary Modifier Integration:** Maintain TF-IDF keyword extraction for descriptive UI features.
- **Hybrid Scoring Formula:** Calculate lexical valence ($80\%$ primary weight) and evaluate polarity of top TF-IDF extracted features ($20\%$ secondary weight) to produce the baseline score before applying the engagement multiplier:
  $$\text{Base Score} = 0.80 \times \text{Lexicon Score} + 0.20 \times \text{TFIDF Polarity}$$

## 3. Engagement-Weighted Aggregation & Statistical Confidence (`app/analysis/signal_generator.py`)
- **Engagement-Weighted Mean:** Replace arithmetic averaging when aggregating stock sentiment across discussions. Weight individual scores by their social interaction velocity (`likes + 3*reposts + 2*replies + 0.1*views` or `engagement_score`).
- **Statistical Confidence Score (0–100):** Calculate confidence based on sample size ($N$), tweet polarity agreement ratio ($\text{Agreement} = \frac{|\text{Bullish} - \text{Bearish}|}{\text{Total}}$), engagement volume, and inverse variance ($1 - \sigma$). High consensus yields high confidence; split consensus yields low confidence.
- **Recalibrated Thresholds (Configurable):**
  - `STRONG BUY`: $> +0.30$
  - `BUY`: $+0.08 \text{ to } +0.30$
  - `NEUTRAL`: $-0.08 \text{ to } +0.08$
  - `SELL`: $-0.30 \text{ to } -0.08$
  - `STRONG SELL`: $< -0.30$

## 4. Market Sentiment Index (MSI) & Stock Level Aggregation (`app/analysis/signal_generator.py`)
- **Market Sentiment Index (MSI):** Generate an overarching index $[-100, +100]$ across all processed streams, accompanied by an overall Market Mood label and overall confidence percentage.
- **Stock-Wise Analytics:** Identify distinct tickers (`RELIANCE`, `TCS`, `INFY`, `HDFCBANK`, `NIFTY`, `BANKNIFTY`) and compute Top Bullish Stocks, Top Bearish Stocks, Mention Counts, and per-stock confidence ratings.

## 5. Dashboard Enhancements (`app/dashboard/`)
- Display Market Sentiment Index headline widget, Overall Market Mood, Top Bullish & Bearish Stock scorecards, Trending Keywords tag cloud, Live Tweet Feed, and improved Ticker Sentiment Tables while strictly preserving existing UI themes and layout aesthetics.
