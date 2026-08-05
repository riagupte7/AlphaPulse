"""
Stateless UI presentation components for AlphaPulse Streamlit dashboard.

Exposes clean module-level widget rendering functions for the Market Sentiment Index (MSI),
stock rankings, KPI signal scorecards, trending keywords, and live discussion streams.
"""

import streamlit as st
import pandas as pd
from typing import List, Dict, Any
from collections import Counter


def render_header() -> None:
    """Render premium top platform header banner with status indication."""
    st.markdown("""
        <div style="background: linear-gradient(90deg, #1E2229 0%, #1A365D 100%); 
                    padding: 1.5rem; border-radius: 10px; border-left: 5px solid #00BFA5; 
                    margin-bottom: 1.5rem; box-shadow: 0 4px 6px -1px rgba(0,0,0,0.3);">
            <h1 style="color: #FFFFFF; margin: 0; font-family: 'Inter', sans-serif;">
                ⚡ AlphaPulse Intelligence Platform
            </h1>
            <p style="color: #A0AEC0; margin-top: 0.4rem; font-size: 1.05rem; margin-bottom: 0;">
                Real-Time Indian Equity Sentiment & Quantitative Signal Analytics
                <span style="float: right; background-color: #046C4E; color: #A3E635; 
                             padding: 2px 10px; border-radius: 15px; font-size: 0.85rem; 
                             font-weight: bold;">● LIVE SYSTEM ONLINE</span>
            </p>
        </div>
    """, unsafe_allow_html=True)


def render_market_sentiment_index_widget(msi_data: Dict[str, Any]) -> None:
    """
    Render prominent headline Market Sentiment Index (MSI) gauge and Market Mood widget.
    
    Args:
        msi_data: Dictionary containing 'msi' (-100 to +100), 'market_mood', and 'confidence_pct'.
    """
    msi_score = msi_data.get("msi", 0.0)
    mood = msi_data.get("market_mood", "Neutral ➖")
    conf = msi_data.get("confidence_pct", 0.0)
    total_vol = msi_data.get("total_discussions", 0)
    
    # Select theme styling based on MSI polarity
    if msi_score >= 8.0:
        bar_color = "#34D399" # Bullish Green
        border_col = "#00E676"
    elif msi_score <= -8.0:
        bar_color = "#F43F5E" # Bearish Red
        border_col = "#FF1744"
    else:
        bar_color = "#9CA3AF" # Neutral Grey
        border_col = "#9E9E9E"
        
    # Translate score (-100 to +100) to percentage width (0% to 100%) for visual scale meter
    meter_pct = int(min(100, max(0, ((msi_score + 100.0) / 200.0) * 100.0)))
    
    widget_html = f"""
        <div style="background-color: #1E2229; border: 1px solid #374151; 
                    border-top: 5px solid {border_col}; border-radius: 10px; 
                    padding: 1.25rem; margin-bottom: 1.75rem; box-shadow: 0 4px 6px rgba(0,0,0,0.25);">
            <div style="display: flex; justify-content: space-between; align-items: center; flex-wrap: wrap;">
                <div>
                    <span style="color: #9CA3AF; font-size: 0.9rem; text-transform: uppercase; letter-spacing: 1px; font-weight: bold;">
                        Headline Indicator
                    </span>
                    <h2 style="margin: 0.2rem 0 0 0; color: #FFFFFF; font-size: 1.85rem;">
                        Market Sentiment Index (MSI): <span style="color: {bar_color};">{msi_score:+.1f}</span>
                    </h2>
                </div>
                <div style="text-align: right; background: #111827; padding: 0.6rem 1.2rem; border-radius: 8px; border: 1px solid #374151;">
                    <span style="color: #9CA3AF; font-size: 0.8rem; display: block;">OVERALL MARKET MOOD</span>
                    <span style="color: #F9FAFB; font-size: 1.35rem; font-weight: bold;">{mood}</span>
                </div>
            </div>
            
            <div style="margin-top: 1.25rem; background: #374151; height: 10px; border-radius: 5px; overflow: hidden; position: relative;">
                <div style="background: linear-gradient(90deg, #FF1744 0%, #9E9E9E 50%, #00E676 100%); width: 100%; height: 100%;"></div>
                <div style="position: absolute; left: calc({meter_pct}% - 3px); top: 0; width: 6px; height: 10px; background: #FFFFFF; box-shadow: 0 0 5px #FFFFFF;"></div>
            </div>
            <div style="display: flex; justify-content: space-between; margin-top: 0.35rem; font-size: 0.75rem; color: #9CA3AF;">
                <span>-100 (Extremely Bearish)</span>
                <span>0 (Neutral)</span>
                <span>+100 (Extremely Bullish)</span>
            </div>

            <div style="margin-top: 1rem; padding-top: 0.75rem; border-top: 1px solid #2D3748; display: flex; justify-content: space-between;">
                <span style="color: #D1D5DB; font-size: 0.9rem;">
                    🔒 <b>Aggregate Confidence:</b> {conf}%
                </span>
                <span style="color: #D1D5DB; font-size: 0.9rem;">
                    💬 <b>Stream Sample Volume:</b> {total_vol} discussions
                </span>
            </div>
        </div>
    """
    st.markdown(widget_html, unsafe_allow_html=True)


def render_stock_rankings(stock_analytics: Dict[str, Any]) -> None:
    """
    Render Top Bullish Stocks and Top Bearish Stocks scorecards alongside an interactive Ticker Sentiment Table.
    
    Args:
        stock_analytics: Dictionary containing 'top_bullish', 'top_bearish', and 'stock_table'.
    """
    top_bullish = stock_analytics.get("top_bullish", [])
    top_bearish = stock_analytics.get("top_bearish", [])
    stock_table = stock_analytics.get("stock_table", [])
    
    if not stock_table:
        return
        
    st.subheader("🏢 Stock-Wise Market Analytics")
    col1, col2 = st.columns(2)
    
    with col1:
        st.markdown("<h4 style='color: #34D399; margin-bottom: 0.5rem;'>🚀 Top Bullish Stocks</h4>", unsafe_allow_html=True)
        if not top_bullish:
            st.info("No strongly bullish equities identified in active timeframe.")
        else:
            for s in top_bullish:
                st.markdown(f"""
                    <div style="background: #1E2229; border: 1px solid #064E3B; border-left: 4px solid #00E676; 
                                border-radius: 6px; padding: 0.75rem; margin-bottom: 0.6rem; display: flex; 
                                justify-content: space-between; align-items: center;">
                        <div>
                            <strong style="color: #FFFFFF; font-size: 1.1rem;">{s['ticker']}</strong>
                            <span style="color: #9CA3AF; font-size: 0.8rem; margin-left: 0.5rem;">({s['mention_count']} items)</span>
                        </div>
                        <div style="text-align: right;">
                            <span style="background: #064E3B; color: #34D399; padding: 2px 8px; border-radius: 4px; font-weight: bold; font-size: 0.8rem;">
                                {s['signal']}
                            </span>
                            <div style="color: #E5E7EB; font-size: 0.9rem; margin-top: 0.2rem;">
                                Score: <b style="color: #34D399;">{s['average_sentiment']:+.3f}</b> | Conf: <b>{s['confidence_pct']}%</b>
                            </div>
                        </div>
                    </div>
                """, unsafe_allow_html=True)
                
    with col2:
        st.markdown("<h4 style='color: #F43F5E; margin-bottom: 0.5rem;'>🐻 Top Bearish Stocks</h4>", unsafe_allow_html=True)
        if not top_bearish:
            st.info("No strongly bearish equities identified in active timeframe.")
        else:
            for s in top_bearish:
                st.markdown(f"""
                    <div style="background: #1E2229; border: 1px solid #4C0519; border-left: 4px solid #FF1744; 
                                border-radius: 6px; padding: 0.75rem; margin-bottom: 0.6rem; display: flex; 
                                justify-content: space-between; align-items: center;">
                        <div>
                            <strong style="color: #FFFFFF; font-size: 1.1rem;">{s['ticker']}</strong>
                            <span style="color: #9CA3AF; font-size: 0.8rem; margin-left: 0.5rem;">({s['mention_count']} items)</span>
                        </div>
                        <div style="text-align: right;">
                            <span style="background: #4C0519; color: #F43F5E; padding: 2px 8px; border-radius: 4px; font-weight: bold; font-size: 0.8rem;">
                                {s['signal']}
                            </span>
                            <div style="color: #E5E7EB; font-size: 0.9rem; margin-top: 0.2rem;">
                                Score: <b style="color: #F43F5E;">{s['average_sentiment']:+.3f}</b> | Conf: <b>{s['confidence_pct']}%</b>
                            </div>
                        </div>
                    </div>
                """, unsafe_allow_html=True)
                
    with st.expander("📋 View Full Ticker Sentiment Table", expanded=False):
        df_stocks = pd.DataFrame(stock_table)
        df_stocks = df_stocks.rename(columns={
            "ticker": "Ticker Symbol",
            "mention_count": "Mentions",
            "average_sentiment": "Avg Sentiment",
            "confidence_pct": "Confidence (%)",
            "signal": "Trading Signal"
        })
        st.dataframe(df_stocks, use_container_width=True, hide_index=True)


def render_kpi_cards(signals: List[Dict[str, Any]]) -> None:
    """
    Render responsive KPI scorecards displaying calibrated trading signals (STRONG BUY to STRONG SELL)
    and statistical consensus confidence percentages.
    
    Args:
        signals: List of calculated signal dictionaries from repository storage.
    """
    if not signals:
        st.info("No active quantitative signals currently available in storage repository.")
        return
        
    st.subheader("📊 Recent Trading Signals & Signal Confidence")
    cols = st.columns(min(len(signals), 3))
    
    for idx, sig in enumerate(signals):
        col_idx = idx % 3
        with cols[col_idx]:
            ticker = sig.get("ticker", "Unknown")
            stance = sig.get("signal", "NEUTRAL")
            conf_pct = sig.get("confidence_pct", 0.0)
            avg_sent = sig.get("average_sentiment", 0.0)
            vol = sig.get("discussion_volume", 0)
            
            if "BUY" in stance:
                border_color = "#00E676"
                bg_badge = "background-color: #064E3B; color: #34D399;"
                icon = "🚀"
            elif "SELL" in stance:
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
                        <h3 style="margin: 0; color: #F3F4F6; font-size: 1.2rem;">{ticker}</h3>
                        <span style="{bg_badge} padding: 3px 8px; border-radius: 4px; 
                                     font-weight: bold; font-size: 0.75rem;">{icon} {stance}</span>
                    </div>
                    <div style="margin-top: 0.8rem; border-top: 1px solid #2D3748; padding-top: 0.6rem;">
                        <span style="color: #9CA3AF; font-size: 0.85rem;">Signal Confidence:</span>
                        <span style="float: right; color: #FFFFFF; font-weight: bold; font-size: 1.05rem;">
                            {conf_pct}%
                        </span>
                    </div>
                    <div style="margin-top: 0.35rem;">
                        <span style="color: #9CA3AF; font-size: 0.85rem;">Weighted Sentiment:</span>
                        <span style="float: right; color: {'#34D399' if avg_sent>0 else '#F43F5E' if avg_sent<0 else '#D1D5DB'}; font-weight: bold;">
                            {avg_sent:+.3f}
                        </span>
                    </div>
                    <div style="margin-top: 0.35rem;">
                        <span style="color: #9CA3AF; font-size: 0.85rem;">Analyzed Volume:</span>
                        <span style="float: right; color: #D1D5DB; font-weight: 500;">{vol} items</span>
                    </div>
                </div>
            """
            st.markdown(card_html, unsafe_allow_html=True)


def render_trending_keywords(df: pd.DataFrame, top_n: int = 15) -> None:
    """
    Aggregate TF-IDF extracted keyword strings and display a styled Trending Keywords array.
    """
    if df is None or df.empty or "extracted_keywords" not in df.columns:
        return
        
    st.subheader("🔥 Trending Market Keywords (TF-IDF Identified)")
    all_terms: List[str] = []
    for tag_str in df["extracted_keywords"].dropna().astype(str):
        for term in tag_str.split(","):
            clean_term = term.strip()
            if clean_term and len(clean_term) > 2:
                all_terms.append(clean_term)
                
    counts = Counter(all_terms).most_common(top_n)
    if not counts:
        st.write("No prominent trending keywords currently indexed.")
        return
        
    tag_html_list = []
    for word, freq in counts:
        # Style prominent terms as sleek dark badges
        tag_html_list.append(
            f"<span style='display: inline-block; background: #1E2229; border: 1px solid #374151; "
            f"color: #38BDF8; padding: 5px 12px; border-radius: 20px; margin: 4px; font-size: 0.9rem; "
            f"font-weight: 500;'>🏷️ {word} <small style='color: #9CA3AF;'>({freq})</small></span>"
        )
    st.markdown(f"<div style='margin-bottom: 1.5rem;'>{' '.join(tag_html_list)}</div>", unsafe_allow_html=True)


def render_data_table(df: pd.DataFrame) -> None:
    """
    Render interactive styled Live Tweet Feed and Discussion Table containing authors, text,
    extracted keywords, engagement numbers, and sentiment ratings.
    """
    st.subheader("💬 Live Tweet Feed & Discussion Table")
    if df is None or df.empty:
        st.write("No discussion records available to display.")
        return
        
    display_cols = ["query", "username", "text", "extracted_keywords", "sentiment_label", "composite_score", "likes", "retweets"]
    available_cols = [c for c in display_cols if c in df.columns]
    
    display_df = df[available_cols].copy()
    col_mapping = {
        "query": "Target Query",
        "username": "User Handle",
        "text": "Discussion Text",
        "extracted_keywords": "Trending Keywords",
        "sentiment_label": "Sentiment",
        "composite_score": "Score",
        "likes": "Likes",
        "retweets": "Reposts"
    }
    display_df = display_df.rename(columns=col_mapping)
    
    st.dataframe(
        display_df,
        use_container_width=True,
        hide_index=True,
        height=450
    )
