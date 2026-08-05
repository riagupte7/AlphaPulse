"""
Main Streamlit Dashboard GUI application runtime for AlphaPulse.

Loads persisted Parquet datasets from repository storage, coordinates reactive sidebar filters,
and displays quantitative trading signals and charts with zero class wrapper overhead.
"""

import streamlit as st
import pandas as pd

from app.storage.repository import load_data, load_signals
from app.dashboard.charts import plot_sentiment_momentum, plot_volume_breakdown
from app.dashboard.components import render_header, render_kpi_cards, render_data_table

# Enforce professional wide screen browser rendering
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
            
        st.caption("AlphaPulse Quantitative Engineering Platform v0.1.0")
        
    # Load core data and signals
    signals = get_cached_signals()
    
    # Filter dataset based on sidebar query selector
    filtered_df = df.copy() if not df.empty else pd.DataFrame()
    filtered_signals = signals
    
    if selected_query != "All Target Queries" and not df.empty:
        filtered_df = df[df["query"] == selected_query].reset_index(drop=True)
        filtered_signals = [sig for sig in signals if sig.get("ticker") == selected_query]
        
    # Section 1: Top KPI Scorecards (Bullish/Neutral/Bearish with confidence percentage)
    render_kpi_cards(filtered_signals)
    st.markdown("---")
    
    # Section 2: Interactive Dual-Axis Chart & Donut Distribution
    col1, col2 = st.columns([3, 2])
    with col1:
        fig_traj = plot_sentiment_momentum(filtered_df)
        st.plotly_chart(fig_traj, use_container_width=True)
    with col2:
        fig_pie = plot_volume_breakdown(filtered_df)
        st.plotly_chart(fig_pie, use_container_width=True)
        
    st.markdown("---")
    
    # Section 3: Detailed Discussion Table & TF-IDF Keywords
    render_data_table(filtered_df)


if __name__ == "__main__":
    main()
