# AlphaPulse Live Analytics Dashboard Architecture

This document specifies the graphical UI software design, modular display components, time-series plotting logic, and performance rendering strategy for the AlphaPulse visual dashboard (`app/dashboard`).

---

## 1. UI Design Principles & UX Vision

The AlphaPulse presentation dashboard is engineered specifically for active financial traders, quantitative portfolio managers, and risk research professionals.

### Primary UX Standards:
- **Zero-Friction Comprehension:** Key metrics (Market Sentiment Velocity, Bull vs. Bear Ratios, Alpha Signal Actions) must be visible instantly in top-level dashboard header summaries without unnecessary vertical scrolling.
- **High Visual Contrast & Dark-Mode Trading Aesthetic:** Utilizes sophisticated modern design palettes (dark obsidian canvas, vibrant neon indicators for buy/sell momentum, glassmorphism card panels) optimized for multimonitor trading desktop layouts.
- **Reactive Decoupled Rendering:** UI rendering is decoupled from long-running calculations; chart refreshes evaluate instantaneously by tapping pre-calculated Parquet tabular aggregations.

---

## 2. Component Hierarchy & Modular Structure

In alignment with Clean Architecture and DRY (Don't Repeat Yourself) tenets, the dashboard avoids monolithic spaghetti UI code by subdividing rendering logic across three specialized modules:

```
┌────────────────────────────────────────────────────────────────────────┐
│ Main Streamlit Container (app/dashboard/app.py)                        │
│                                                                        │
│   ┌──────────────────────────────────────────────────────────────────┐ │
│   │ Sidebar Controls & Filtering Panel (app/dashboard/components.py) │ │
│   │  - Ticker Selection | Time Horizon Toggle | Auto-Refresh Config  │ │
│   └──────────────────────────────────────────────────────────────────┘ │
│                                                                        │
│   ┌──────────────────────────────────────────────────────────────────┐ │
│   │ KPI Scorecards & Live Alert Badges (app/dashboard/components.py) │ │
│   │  - Aggregate Market Sentiment | Volatility Index | Signal Alert  │ │
│   └──────────────────────────────────────────────────────────────────┘ │
│                                                                        │
│   ┌──────────────────────────────────────────────────────────────────┐ │
│   │ Interactive Visualizations & Plots (app/dashboard/charts.py)     │ │
│   │  ├── Plotly EWMA Sentiment Momentum Time-Series Curve            │ │
│   │  ├── Bull vs. Bear Discussion Volume Histogram Distribution      │ │
│   │  └── Dynamic Real-Time Bull/Bear Word Cloud Renderers            │ │
│   └──────────────────────────────────────────────────────────────────┘ │
└────────────────────────────────────────────────────────────────────────┘
```

---

## 3. Module Roles & Responsibilities

### `app/dashboard/app.py`
- Serves as the master execution point invoked via `streamlit run app/dashboard/app.py`.
- Configures global Streamlit page properties (`st.set_page_config`, custom CSS stylesheet injection, theme layouts).
- Coordinates state management (`st.session_state`) and instantiates repository readers to ingest current Parquet time-series frames.
- Organizes UI container layout grids and manages asynchronous polling cycles.

### `app/dashboard/components.py`
- Implements specialized, reusable presentation functions generating isolated visual artifacts:
  - `render_header_banner()`: Top-level branding and pipeline operational status indicator.
  - `render_kpi_metrics(df)`: Generates dynamic numerical summary scorecards featuring delta percentage indicators compared to previous sessions.
  - `render_ticker_filter_sidebar()`: Form controls managing user selection parameters (e.g., isolating `$RELIANCE` vs `#Nifty50`).
  - `render_raw_discussion_table()`: Styled, searchable interactive dataframe view displaying underlying tweets and AI confidence ratings.

### `app/dashboard/charts.py`
- Encapsulates sophisticated charting algebra utilizing **Plotly Graph Objects (`plotly.graph_objects`)** and **Plotly Express**:
  - `build_sentiment_trajectory_chart(df)`: Renders dual-axis interactive line plots mapping sentiment velocity curves against total discussion volume over temporal axes.
  - `build_volume_breakdown_chart(df)`: Constructs grouped color-coded bar charts showing volume divergence between positive, neutral, and negative chatter.
  - `build_sentiment_wordcloud(df, sentiment_type)`: Dynamically generates frequency-weighted visual typography mapping predominant terms within bullish or bearish cohorts.

---

## 4. Real-Time Data Synchronization Engine

To deliver seamless interactive performance without UI locking or application lag:
1. **Cached Data Ingestion (`@st.cache_data`):** Repository querying interactions utilize time-bounded memoization triggers (`ttl=15`), preventing repetitive disk re-reading during standard user widget interaction (e.g., hovering over chart tooltips).
2. **Background Polling:** Integrates scheduled re-execution intervals to check storage directories for newly landed Parquet partitions, triggering targeted layout redraws only upon detecting data schema progression.
