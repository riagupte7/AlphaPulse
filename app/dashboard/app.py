"""
Main Streamlit Dashboard GUI application runtime for AlphaPulse.

Loads persisted datasets and signals from repository storage and coordinates presentation
of headline Market Sentiment Index (MSI), stock rankings, trending keywords, charts, and live feed.
"""

import sys
from pathlib import Path

# Fix module shadowing: ensure repository root is at sys.path[0] and remove local dashboard script directory
# to prevent 'app.py' from shadowing the root 'app' package when launched directly via Streamlit.
_repo_root = str(Path(__file__).resolve().parent.parent.parent)
_local_dir = str(Path(__file__).resolve().parent)

if _repo_root not in sys.path:
    sys.path.insert(0, _repo_root)

sys.path = [p for p in sys.path if p not in (_local_dir, "")]

if "app" in sys.modules and not hasattr(sys.modules["app"], "__path__"):
    del sys.modules["app"]

import streamlit as st
import pandas as pd

from app.storage.repository import load_data, load_signals
from app.analysis.signal_generator import generate_market_sentiment_index, generate_stock_analytics
from app.dashboard.charts import plot_sentiment_momentum, plot_volume_breakdown
from app.dashboard.components import (
    render_header,
    render_market_sentiment_index_widget,
    render_stock_rankings,
    render_kpi_cards,
    render_trending_keywords,
    render_data_table,
)

st.set_page_config(
    page_title="AlphaPulse | Live Market Intelligence",
    page_icon="⚡",
    layout="wide",
    initial_sidebar_state="expanded"
)


@st.cache_data(ttl=15, show_spinner=False)
def get_cached_repository_data() -> pd.DataFrame:
    """Retrieve processed analytical dataset from Parquet repository with 15s Streamlit caching."""
    return load_data(category="processed", filename="latest_data.parquet")


@st.cache_data(ttl=15, show_spinner=False)
def get_cached_signals() -> list:
    """Retrieve quantitative trading signals from Parquet repository."""
    return load_signals(filename="latest_signals.parquet")


def main():
    """Main execution loop for Streamlit analytics presentation interface."""
    render_header()
    
    with st.sidebar:
        st.title("🎛️ Analytics Controls")
        st.write("Filter real-time quantitative sentiment stream across Indian stock markets.")
        
        df = get_cached_repository_data()
        all_queries = ["All Target Queries"]
        if not df.empty and "query" in df.columns:
            unique_queries = sorted(df["query"].unique().tolist())
            all_queries.extend(unique_queries)
            
        selected_query = st.selectbox("Target Query Symbol", options=all_queries, index=0)
        st.markdown("---")
        if st.button("🔄 Reload Repository Data", use_container_width=True):
            get_cached_repository_data.clear()
            get_cached_signals.clear()
            st.rerun()
            
        st.caption("AlphaPulse Quantitative Engineering Platform v0.2.0")
        
    if df.empty:
        st.warning(
            "⚠️ **Repository Warehouse Currently Unpopulated**\n\n"
            "No analytical Parquet datasets were found in repository storage. To harvest live market discussions, execute the quant pipeline from your terminal:\n\n"
            "```bash\npython -m app.main\n```\n"
            "Once completed, click **Reload Repository Data** in the analytics sidebar."
        )
        return

    signals = get_cached_signals()
    filtered_df = df.copy()
    filtered_signals = signals
    
    if selected_query != "All Target Queries":
        filtered_df = df[df["query"] == selected_query].reset_index(drop=True)
        filtered_signals = [sig for sig in signals if sig.get("ticker") == selected_query]
        
    # Section 1: Headline Market Sentiment Index (MSI) & Mood
    msi_data = generate_market_sentiment_index(filtered_df)
    render_market_sentiment_index_widget(msi_data)
    
    # Section 2: Stock-Level Aggregation (Top Bullish / Bearish Rankings)
    stock_analytics = generate_stock_analytics(filtered_df)
    render_stock_rankings(stock_analytics)
    st.markdown("---")
    
    # Section 3: Recent Trading Signals & Statistical Confidence
    render_kpi_cards(filtered_signals)
    st.markdown("---")
    
    # Section 4: Trending Keywords Tag Cloud
    render_trending_keywords(filtered_df)
    
    # Section 5: Interactive Dual-Axis Momentum & Bullish vs Bearish Distribution Chart
    col1, col2 = st.columns([3, 2])
    with col1:
        fig_traj = plot_sentiment_momentum(filtered_df)
        st.plotly_chart(fig_traj, use_container_width=True)
    with col2:
        fig_pie = plot_volume_breakdown(filtered_df)
        st.plotly_chart(fig_pie, use_container_width=True)
        
    st.markdown("---")
    
    # Section 6: Live Tweet Feed & Detailed Discussion Table
    render_data_table(filtered_df)


if __name__ == "__main__":
    main()
