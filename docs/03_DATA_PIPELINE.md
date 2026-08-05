# AlphaPulse Data Pipeline & Processing Architecture

This document maps the lifecycle of textual social streams throughout the AlphaPulse pipeline, outlining data acquisition routines, cleansing operations, deduplication strategies, normalization rules, and columnar persistence mechanics.

---

## 1. End-to-End Data Lifecycle Workflow

The AlphaPulse data infrastructure translates raw, unregulated social network discourse into pristine, machine-learning ready time-series tabular representations.

```mermaid
flowchart TD
    subgraph INGESTION [Scraper Layer]
        A[X/Twitter Live Streams] --> B[Selenium WebDriver Dom Interactivity]
        B --> C[DOM Parser: Extractions of Text, Author, Timestamp, Engagement]
        C --> D[Raw Payload Storage: data/raw/timestamp_batch.json]
    end

    subgraph PROCESSING [Processing & Engineering Layer]
        D --> E[Cleaner: Noise Filter, HTML Unescaping, URL Removal]
        E --> F[Deduplicator: Exact Hash & Fuzzy Levenshtein Checks]
        F --> G[Normalizer: Ticker Standardization, Hinglish Mapping, Emojis]
        G --> H[Feature Engineering: Engagement Ratio, Character Metrics, Velocity]
    end

    subgraph STORAGE [Storage Infrastructure]
        H --> I[PyArrow Serialization: Strict Column Schema Validation]
        I --> J[Parquet Staging: data/parquet/partition_df.tmp]
        J -->|Atomic Rename| K[(Production Warehouse: data/parquet/2026/08/*.parquet)]
    end
```

---

## 2. Detailed Stage Breakdowns

### Stage 1: Ingestion & Extraction (`app.scraper`)
- **Execution Target:** Automates targeted querying across primary Indian Equities hashtags (`#Nifty50`, `#BankNifty`, `#Intraday`, `#StockMarketIndia`, `#Sensex`, `$RELIANCE`, `$TCS`, `$HDFCBANK`).
- **Extracted Attributes:**
  - `tweet_id`: Unique platform identifier string.
  - `created_at`: Raw UTC/IST timestamp string.
  - `author_id` & `handle`: Anonymized user account identifiers.
  - `content`: Complete UTF-8 text string including emojis and structural markup.
  - `likes`, `retweets`, `replies`: Integer metrics capturing social engagement velocity.

### Stage 2: Data Cleansing (`app.processing.cleaner`)
- **Sanitization Strategy:**
  - Removes non-printable control byte sequences and malformed encoding residuals.
  - Converts HTML escaped entities (`&amp;`, `&gt;`, `&#39;`) back into pure character symbols.
  - Strips hyper-links (`https://...`, `t.co/...`), referral tags, and commercial marketing suffixes using compiled, pre-indexed Regular Expressions.
  - Filters out known spam profiles and automated giveaway robot account constructs.

### Stage 3: Deduplication (`app.processing.deduplicator`)
- **Problem:** Financial chatter experiences extreme replication via bots and promotional syndication loops.
- **Methodology:**
  1. **Exact Matching:** Fast O(1) hash table verifications against historical `tweet_id` sets across active streaming sessions.
  2. **Content Normalization Hash (MinHash / SHA-256):** Computes hash representations over stripped alphanumeric text skeletons to detect verbatim reposts across heterogeneous author identities.

### Stage 4: Text Normalization (`app.processing.normalizer`)
- **Vernacular Standardization:** Converts Indian trader syntax variants into unified structural lexemes.
  - **Ticker Unification:** Configures `$TCS.NSE`, `TCS Ltd`, `#TCS`, and `$TCS` into a unified target entity tag: `EQUITY:NSE:TCS`.
  - **Emoji Semantics Translation:** Translates graphical symbols into tokenizable financial modifiers (e.g., 🚀/📈 ➔ `_EMOJI_BULLISH_`, 📉/🐻/💔 ➔ `_EMOJI_BEARISH_`).
  - **Case & Punctuation Alignment:** Preserves vital punctuation required for sentiment expression while eliminating consecutive redundant exclamation points and capitalization noise.

### Stage 5: Feature Engineering (`app.processing.feature_engineering`)
- Generates numeric input parameters tailored for analytical predictive evaluation:
  - `engagement_score`: Weighted index calculation ($Likes + 3 \times Retweets + 2 \times Replies$).
  - `text_length`, `word_count`, `hashtag_density`: Explanatory lexical ratios.
  - `is_verified`: Boolean indicator marking institutional credibility of accounts.
  - `ticker_mention_count`: Integer measuring scope of equity concentration per discussion.

---

## 3. Storage Architecture: Why Parquet?

AlphaPulse implements an abstract repository pattern utilizing **Apache Parquet** formatted columnar files supported by the **PyArrow** computing engine.

### Rationale:
1. **Columnar Read Optimization:** Dashboard charts frequently request single time-series columns (e.g., `created_at`, `sentiment_score`, `engagement_score`) while skipping bulky UTF-8 text payloads. Parquet eliminates redundant disk I/O by isolating column allocations.
2. **Compression Efficiency:** Utilizing dictionary encoding combined with **Snappy / Zstandard** algorithms compresses high-frequency text strings and repeated equity ticker names by up to 75% compared to raw CSV or SQL databases.
3. **Partitioning Scheme:** Data splits naturally across temporal filesystem paths (`/data/parquet/year=YYYY/month=MM/day=DD/hour=HH/*.parquet`), enabling zero-latency query pruning during time-window dashboard filtering.
