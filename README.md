# AlphaPulse ⚡ 

**Real-Time Indian Stock Market Intelligence & Sentiment Platform**

[![Python Version](https://img.shields.io/badge/python-3.10%2B-blue.svg)](https://www.python.org/downloads/)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](https://opensource.org/licenses/MIT)
[![Code Style: Black](https://img.shields.io/badge/code%20style-black-000000.svg)](https://github.com/psf/black)
[![Architecture: Clean](https://img.shields.io/badge/architecture-clean-brightgreen.svg)](docs/01_ARCHITECTURE.md)

---

## Project Overview

**AlphaPulse** is an enterprise-grade, real-time quant infrastructure platform engineered for Indian stock market intelligence. It automates the extraction of unstructured discussions from social media platforms (primarily X/Twitter), processes and cleanses financial text, evaluates trading sentiment through specialized AI/NLP models, and projects live sentiment indices onto an interactive analytical dashboard.

Designed specifically for financial analysts, algorithmic traders, and quantitative researchers, AlphaPulse condenses tens of thousands of market discussions into actionable trading signals in real time, eliminating the friction of manual sentiment monitoring.

---

## Problem Statement

In contemporary financial markets, retail and institutional retail flows are heavily impacted by social sentiment and narrative dynamics on platforms like X (formerly Twitter). For Indian Equities (NSE/BSE, NIFTY 50, Bank Nifty, Midcaps), breaking narratives—ranging from quarterly earnings leaks to macroeconomic rumors—often precipitate high-frequency volatility before mainstream news distribution.

However, extracting alpha from unmanaged social streams presents massive structural challenges:
1. **High Signal-to-Noise Ratio (SNR):** Over 85% of financial tweets contain spam, promotions, or irrelevant chatter.
2. **Linguistic Complexity:** Indian market discourse employs unique vernacular, tickers (`$RELIANCE`, `#HDFCBANK`, `#BankNifty`), emoji semantics (🚀, 📈, 📉, 🐻), and English/Hinglish structural hybrids.
3. **Latency:** Manual observation fails to process high-volume tweet frequency during early trading hours (09:15 AM - 09:45 AM IST).
4. **Data Fragmentation:** Traditional trading systems lack scalable ingestion conduits for real-time text sentiment integration.

**AlphaPulse** solves these challenges by deploying an automated, resilient extraction pipeline and financial NLP architecture to quantify social market psychology into structured, low-latency alpha signals.

---

## Features

- **Automated Social Extraction:** Autonomous Selenium-based ingestion engine targeting Indian financial hashtags and cash/derivative equity tickers.
- **Enterprise Data Scrubbing & Normalization:** Modular cleaning pipeline handling noise filtration, deduplication, URL/mention extraction, and Indian ticker standardization.
- **Financial NLP & Sentiment Scoring:** Hybrid sentiment evaluation combining TF-IDF extraction, proprietary finance lexicons, and machine learning sentiment classification.
- **Quantitative Signal Generation:** Algorithmic conversion of probability confidence intervals into calibrated long/short/neutral trading signals.
- **Parquet-Backed Data Warehouse:** Columnar data persistence via PyArrow for ultra-fast time-series analytical reads and reduced storage footprint.
- **Interactive Live Analytics Dashboard:** Streamlit & Plotly-powered interface presenting volume aggregations, sentiment trajectories, momentum indicators, and word clouds in real time.
- **Configurable Architecture:** Centralized runtime settings powered by environmental overrides and typed configuration structures.

---

## High-Level Architecture

AlphaPulse operates under strict **Clean Architecture** and **SOLID** engineering standards, separating domain extraction, transformation logic, analytical inference, storage, and UI visualization into decoupled strata.

```
       [ X (Twitter) Social Streams & Ticker Discussions ]
                              │
                              ▼
  ┌───────────────────────────────────────────────────────┐
  │ 1. SCRAPER LAYER (app/scraper)                        │
  │    Browser Engine ➔ DOM Extraction ➔ Raw Parser      │
  └───────────────────────────┬───────────────────────────┘
                              │ (Raw Datasets)
                              ▼
  ┌───────────────────────────────────────────────────────┐
  │ 2. PROCESSING LAYER (app/processing)                  │
  │    Cleaner ➔ Deduplication ➔ Normalizer ➔ Features    │
  └───────────────────────────┬───────────────────────────┘
                              │ (Cleaned & Featureized DataFrame)
                              ▼
  ┌───────────────────────────────────────────────────────┐
  │ 3. ANALYSIS LAYER (app/analysis)                      │
  │    TF-IDF ➔ Finance Lexicon ➔ Sentiment ML ➔ Signals │
  └───────────────────────────┬───────────────────────────┘
                              │ (Quant Sentiment Signals)
                              ▼
  ┌───────────────────────────────────────────────────────┐
  │ 4. STORAGE LAYER (app/storage)                        │
  │    Repository Pattern ➔ Columnar Parquet Handler      │
  └───────────────────────────┬───────────────────────────┘
                              │ (High-Speed Time-Series Reads)
                              ▼
  ┌───────────────────────────────────────────────────────┐
  │ 5. DASHBOARD LAYER (app/dashboard)                    │
  │    Live Streamlit Interactive Metrics & Plotly Charts │
  └───────────────────────────────────────────────────────┘
```

---

## Technology Stack

| Component | Technologies & Frameworks |
| :--- | :--- |
| **Core Runtime** | Python 3.10+ |
| **Ingestion & Web Scraping** | Selenium, webdriver-manager, BeautifulSoup4, lxml |
| **Data Engineering** | Pandas, NumPy, PyArrow (Parquet) |
| **Machine Learning & NLP** | scikit-learn, WordCloud, Regex Normalizers |
| **Visualization & UI** | Streamlit, Plotly (Interactive Charts) |
| **Configuration & Ops** | python-dotenv, setuptools |
| **Code Quality & Testing** | pytest, pytest-cov, mypy, black, ruff |

---

## Folder Structure

```
alphapulse/
├── app/                     # Core application package (Clean Architecture)
│   ├── scraper/             # Web browser management and extraction logic
│   ├── processing/          # Text cleansing, deduplication, and normalizers
│   ├── analysis/            # NLP model pipelines, sentiment & quant signal generator
│   ├── storage/             # Data persistence and Parquet repository abstractions
│   ├── dashboard/           # Live Streamlit analytical presentation view
│   ├── utils/               # Centralized config, logger, and common utilities
│   └── main.py              # System entry point and orchestrator loop
│
├── data/                    # Data processing staging (Excluded from version control)
│   ├── raw/                 # Raw extracted HTML/JSON archives
│   ├── processed/           # Intermediate sanitized structured DataFrames
│   └── parquet/             # Production optimized columnar storage tables
│
├── docs/                    # Technical & architectural specifications
├── logs/                    # Runtime application system diagnostic logs
├── output/                  # Generated model checkpoints and export summaries
├── tests/                   # Automated unit, integration, and contract tests
│
├── README.md                # Project architectural overview and guide
├── requirements.txt         # Package dependency specification
├── pyproject.toml           # Modern Python packaging and linting rules
├── .gitignore               # Repository ignore declarations
└── LICENSE                  # MIT software distribution license
```

---

## Setup Instructions

### 1. Prerequisites
Ensure you have Python **3.10** or newer installed on your workstation or Linux server. Google Chrome or Chromium should be present for WebDriver automations.

### 2. Environment Initialization
Clone the repository and spin up an isolated virtual environment:

```bash
git clone https://github.com/your-org/alphapulse.git
cd alphapulse

# Create and activate a dedicated virtual environment
python -m venv venv

# On Windows (PowerShell):
.\venv\Scripts\activate

# On Linux / macOS:
source venv/bin/activate
```

### 3. Install Dependencies
Install all core infrastructure and development dependencies:

```bash
pip install --upgrade pip
pip install -r requirements.txt
pip install -e .[dev]
```

### 4. Configuration Setup
Create a `.env` deployment file in the repository root (copied from internal system defaults):

```bash
# Example .env properties
LOG_LEVEL="INFO"
MAX_TWEETS_PER_SESSION=500
REFRESH_INTERVAL_SECONDS=60
HEADLESS_BROWSER=true
PARQUET_COMPRESSION="snappy"
```

### 5. Execution Modes

**Run the Full Intelligence Extraction Pipeline:**
```bash
python -m app.main
```

**Launch the Live Trading Analytics Dashboard:**
```bash
streamlit run app/dashboard/app.py
```

---

## Future Scope

- **Real-Time Websocket Integrations:** Transitioning from scraping automations to licensed streaming API endpoints (NSE data feeds and official social APIs).
- **Deep Learning / LLM Upgrade:** Replacing linear hybrid classifiers with fine-tuned FinBERT and Quantized LLM inference endpoints for improved sarcasm and Hindi-English dialect comprehension.
- **Options Greeks Integration:** Correlating social sentiment anomalies directly against Nifty/BankNifty Implied Volatility (IV) skews and Options Options Chain Open Interest (OI) buildup.
- **Kafka / Flink Streaming Pipeline:** Scaling data routing via Apache Kafka and stream transformations via Apache Flink for sub-second algorithmic execution signaling.
- **Automated Brokerage webhook routing:** Integrating Zerodha Kite Connect and Interactive Brokers (IBKR) APIs to execute automated risk-managed delta-neutral execution orders based on sentiment signals.
