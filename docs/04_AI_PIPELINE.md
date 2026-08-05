# AlphaPulse AI & Quant Sentiment Pipeline Architecture

This document delineates the mathematical, statistical, and algorithmic design of the AlphaPulse Quantitative Intelligence Layer (`app/analysis`).

---

## 1. AI Pipeline Objectives

The foundational mission of the AlphaPulse AI layer is to transform clean financial discourse into quantitative, highly calibrated sentiment scoring vectors and discrete algorithmic trading signals. It is architected to perform robustly under noisy social environments without sacrificing inference latency.

---

## 2. Hybrid Sentiment Evaluation Framework

To attain accurate sentiment scores across complex Indian financial text, AlphaPulse utilizes a **Three-Tier Hybrid Consensus Engine** that interleaves rule-based lexicons with machine learning statistical inference.

```
                  [ Cleaned & Normalized Equity Discussion ]
                                      │
           ┌──────────────────────────┼──────────────────────────┐
           ▼                          ▼                          ▼
  ┌──────────────────┐       ┌──────────────────┐       ┌──────────────────┐
  │ 1. Lexicon Scorer│       │ 2. TF-IDF Engine │       │ 3. Confidence    │
  │  (Domain Dict)   │       │  (N-gram Stats)  │       │    Evaluator     │
  └────────┬─────────┘       └────────┬─────────┘       └────────┬─────────┘
           │                          │                          │
           │ (Lexical Score [-1, 1])  │ (ML Probability Vector)  │ (Weighting Alpha)
           └──────────────────────────┼──────────────────────────┘
                                      │
                                      ▼
                      [ Composite Consensus Matrix ]
                                      │
                                      ▼
                      ┌────────────────────────────────┐
                      │ Signal Generator Engine        │
                      │  (Long / Short / Hold Signals) │
                      └────────────────────────────────┘
```

---

## 3. Component Deep Dive

### 3.1 Domain-Specific Financial Lexicon (`finance_dictionary.py`)
Standard general-purpose NLP sentiment analyzers perform poorly in capital markets because terms like *“short”*, *“bear”*, *“put”*, *“cut”*, and *“loss”* possess domain-specific implications depending on surrounding context.
- AlphaPulse integrates a specialized, highly weighted Indian Trading Lexicon containing over 2,500 curated N-grams:
  - **Bullish Modifiers (+0.2 to +1.0):** `breakout`, `upper circuit`, `all time high`, `ath`, `accumulation`, `short covering`, `bull run`, `multi-bagger`, `buy on dip`, `calls active`, `_EMOJI_BULLISH_`.
  - **Bearish Modifiers (-0.2 to -1.0):** `breakdown`, `lower circuit`, `heavy distribution`, `selling pressure`, `gap down`, `support breached`, `long unverified dump`, `trapped`, `put buying`, `_EMOJI_BEARISH_`.
- Implements valence shifting modifiers to handle negation constructs (e.g., *"No selling pressure observed"* triggers polarity inversion).

### 3.2 TF-IDF & ML Statistical Vectorizer (`tfidf.py`, `sentiment.py`)
- **TF-IDF Transformation:** Extracts unigram, bigram, and trigram ($N \in [1,3]$) Term Frequency-Inverse Document Frequency numerical features over text corpora.
- **Model Classifier:** Utilizes calibrated Linear Support Vector Machines (LinearSVC) and Logistic Regression classifiers trained over benchmark financial sentiment datasets to output calibrated probabilistic probability distributions across three sentiment target classes ($P(\text{Bullish}), P(\text{Neutral}), P(\text{Bearish})$).

### 3.3 Confidence Scoring & Variance Adjusters (`confidence.py`)
Not all discussions carry equivalent market validity. A tweet with 2,000 retweets from an established market research account carries greater alpha weight than an unverified user tweet with zero interactions.

$$\text{Confidence Score } (\Omega) = \sigma(w_1 \cdot \log(1 + \text{Engagement}) + w_2 \cdot \text{LexicalDensity} + w_3 \cdot \text{ModelEntropy})$$

where $\sigma$ represents a bounded sigmoidal conversion ensuring $\Omega \in (0.0, 1.0]$.

---

## 4. Quantitative Signal Generator (`signal_generator.py`)

The terminal stage of the intelligence pipeline synthesizes aggregate temporal sentiment into clear trading signals mapped to targeted market underlying instruments.

### Algorithm Logic:
1. **Temporal Window Aggregation:** Computes rolling exponentially weighted moving averages (EWMA) of sentiment scores over designated observation horizons (e.g., 5-minute and 15-minute windows).
2. **Threshold Calibration Strategy:**
   - **STRONG BUY (Signal Index: +2):** $\text{EWMA}_{\text{score}} \ge +0.45 \text{ and } \Omega_{\text{aggregate}} \ge 0.75$
   - **BUY / LONG ACCUMULATING (+1):** $\text{EWMA}_{\text{score}} \ge +0.20 \text{ and } \Omega_{\text{aggregate}} \ge 0.60$
   - **NEUTRAL / HOLD (0):** $-0.20 < \text{EWMA}_{\text{score}} < +0.20$ or $\Omega_{\text{aggregate}} < 0.40$ (Low Signal Validity)
   - **SELL / SHORT DISTRIBUTION (-1):** $\text{EWMA}_{\text{score}} \le -0.20 \text{ and } \Omega_{\text{aggregate}} \ge 0.60$
   - **STRONG SELL (-2):** $\text{EWMA}_{\text{score}} \le -0.45 \text{ and } \Omega_{\text{aggregate}} \ge 0.75$
3. **Signal Output Entity:** Outputs clean structural JSON/Parquet dataclass objects embedded with ticker identifier, target horizon, sentiment index, confidence alpha, and underlying source volume metrics.
