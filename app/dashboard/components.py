"""
Stateless UI presentation components for AlphaPulse Streamlit dashboard.

Exposes clean module-level widget rendering functions without unnecessary class wrappers.
"""

import streamlit as st
import pandas as pd
from typing import List, Dict, Any


def render_header() -> None:
    """Render premium top platform header banner with status indication."""
    st.markdown("""
        <div style="background: linear-gradient(90deg, #1E2229 0%, #1A365D 100%); 
                    padding: 1.5rem; border-radius: 10px; border-left: 5px solid #00BFA5; 
                    margin-bottom: 2rem; box-shadow: 0 4px 6px -1px rgba(0,0,0,0.3);">
            <h1 style="color: #FFFFFF; margin: 0; font-family: 'Inter', sans-serif;">
                ⚡ AlphaPulse Intelligence Platform
            </h1>
            <p style="color: #A0AEC0; margin-top: 0.5rem; font-size: 1.05rem; margin-bottom: 0;">
                Real-Time Indian Equity Sentiment & Quantitative Signal Analytics
                <span style="float: right; background-color: #046C4E; color: #A3E635; 
                             padding: 2px 10px; border-radius: 15px; font-size: 0.85rem; 
                             font-weight: bold;">● LIVE SYSTEM ONLINE</span>
            </p>
        </div>
    """, unsafe_allow_html=True)


def render_kpi_cards(signals: List[Dict[str, Any]]) -> None:
    """
    Render responsive multi-column KPI scorecards displaying quantitative trading signals
    and confidence percentages across tracked Indian equities.
    
    Args:
        signals: List of calculated signal dictionaries from repository storage.
    """
    if not signals:
        st.info("No active quantitative signals currently available in storage repository.")
        return
        
    st.subheader("📊 Quantitative Trading Signals")
    
    # Display cards in groups of 3 across responsive Streamlit columns
    cols = st.columns(min(len(signals), 3))
    
    for idx, sig in enumerate(signals):
        col_idx = idx % 3
        with cols[col_idx]:
            ticker = sig.get("ticker", "Unknown")
            stance = sig.get("signal", "Neutral")
            conf_pct = sig.get("confidence_pct", 0.0)
            avg_sent = sig.get("average_sentiment", 0.0)
            vol = sig.get("discussion_volume", 0)
            
            # Select visual styling based on stance
            if stance == "Bullish":
                border_color = "#00E676"
                bg_badge = "background-color: #064E3B; color: #34D399;"
                icon = "🚀"
            elif stance == "Bearish":
                border_color = "#FF1744"
                bg_badge = "background-color: #4C0519; color: #F43F5E;"
                icon = "🐻"
            else:
                border_color = "#9E9E9E"
                bg_badge = "background-color: #374151; color: #D1D5DB;"
                icon = "➖"
                
            card_html = f"""
                <div style="background-color: #1E2229; border: 1px solid #374151; 
                            border-top: 4px solid {border_color}; border-radius: 8px; 
                            padding: 1rem; margin-bottom: 1rem; box-shadow: 0 2px 4px rgba(0,0,0,0.2);">
                    <div style="display: flex; justify-content: space-between; align-items: center;">
                        <h3 style="margin: 0; color: #F3F4F6; font-size: 1.25rem;">{ticker}</h3>
                        <span style="{bg_badge} padding: 3px 8px; border-radius: 4px; 
                                     font-weight: bold; font-size: 0.8rem;">{icon} {stance.upper()}</span>
                    </div>
                    <div style="margin-top: 1rem; border-top: 1px solid #2D3748; padding-top: 0.75rem;">
                        <span style="color: #9CA3AF; font-size: 0.85rem;">Signal Confidence:</span>
                        <span style="float: right; color: #FFFFFF; font-weight: bold; font-size: 1.1rem;">
                            {conf_pct}%
                        </span>
                    </div>
                    <div style="margin-top: 0.4rem;">
                        <span style="color: #9CA3AF; font-size: 0.85rem;">Avg Composite Sentiment:</span>
                        <span style="float: right; color: {'#34D399' if avg_sent>0 else '#F43F5E' if avg_sent<0 else '#D1D5DB'}; font-weight: bold;">
                            {avg_sent:+.3f}
                        </span>
                    </div>
                    <div style="margin-top: 0.4rem;">
                        <span style="color: #9CA3AF; font-size: 0.85rem;">Analyzed Discussions:</span>
                        <span style="float: right; color: #D1D5DB; font-weight: 500;">{vol} items</span>
                    </div>
                </div>
            """
            st.markdown(card_html, unsafe_allow_html=True)


def render_data_table(df: pd.DataFrame) -> None:
    """
    Render interactive styled DataFrame containing individual stock market discussions,
    authors, extracted TF-IDF keywords, and sentiment evaluations.
    
    Args:
        df: Scored analytical DataFrame.
    """
    st.subheader("💬 Live Market Discussion Stream & TF-IDF Features")
    if df is None or df.empty:
        st.write("No discussion records available to display.")
        return
        
    display_cols = ["query", "author", "text", "extracted_keywords", "sentiment_label", "composite_score", "likes"]
    available_cols = [c for c in display_cols if c in df.columns]
    
    display_df = df[available_cols].copy()
    display_df = display_df.rename(columns={
        "query": "Target Query",
        "author": "Author",
        "text": "Discussion Text",
        "extracted_keywords": "TF-IDF Keywords",
        "sentiment_label": "Sentiment",
        "composite_score": "Score",
        "likes": "Likes"
    })
    
    st.dataframe(
        display_df,
        use_container_width=True,
        hide_index=True,
        height=400
    )
