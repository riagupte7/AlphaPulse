"""
Stateless charting module for AlphaPulse Streamlit UI.

Provides clean module-level functions to render interactive Plotly trading visualizations
without Java-style class wrappers.
"""

import pandas as pd
import plotly.graph_objects as go
import plotly.express as px
from typing import Any

# Premium dark trading palette configuration
PALETTE = {
    "BULLISH": "#00E676",
    "NEUTRAL": "#9E9E9E",
    "BEARISH": "#FF1744",
    "BACKGROUND": "#0E1117",
    "CARD_BG": "#1E2229",
    "TEXT": "#E0E0E0",
    "GRID": "#2D3748"
}


def plot_sentiment_momentum(df: pd.DataFrame) -> go.Figure:
    """
    Build an interactive dual-axis chart comparing composite sentiment indices against
    discussion interaction volume across tracked stock queries.
    
    Args:
        df: Scored analytical DataFrame.
        
    Returns:
        Configured Plotly Graph Object figure.
    """
    if df is None or df.empty or "query" not in df.columns:
        fig = go.Figure()
        fig.update_layout(title="No market data available for trajectory charting.", 
                          paper_bgcolor=PALETTE["BACKGROUND"], font=dict(color=PALETTE["TEXT"]))
        return fig
        
    # Aggregate sentiment and interactions by query symbol
    grouped = df.groupby("query").agg(
        avg_sentiment=("composite_score", "mean"),
        total_interactions=("likes", "sum"),
        count=("tweet_id", "count")
    ).reset_index()
    
    fig = go.Figure()
    
    # Primary bar trace: Discussion count volume
    fig.add_trace(go.Bar(
        x=grouped["query"],
        y=grouped["count"],
        name="Discussion Volume",
        marker_color="#3182CE",
        opacity=0.6,
        yaxis="y2"
    ))
    
    # Secondary marker curve: Average composite sentiment index
    colors = [PALETTE["BULLISH"] if s > 0.15 else PALETTE["BEARISH"] if s < -0.15 else PALETTE["NEUTRAL"] 
              for s in grouped["avg_sentiment"]]
              
    fig.add_trace(go.Scatter(
        x=grouped["query"],
        y=grouped["avg_sentiment"],
        name="Composite Sentiment",
        mode="lines+markers",
        marker=dict(size=12, color=colors, line=dict(width=2, color="white")),
        line=dict(width=3, color="#00BFA5"),
        yaxis="y"
    ))
    
    fig.update_layout(
        title="<b>Indian Market Intelligence: Sentiment vs Discussion Volume</b>",
        paper_bgcolor=PALETTE["BACKGROUND"],
        plot_bgcolor=PALETTE["CARD_BG"],
        font=dict(color=PALETTE["TEXT"], family="Inter, sans-serif"),
        hovermode="x unified",
        margin=dict(l=40, r=40, t=60, b=40),
        legend=dict(orientation="h", yanchor="bottom", y=1.02, xanchor="right", x=1),
        yaxis=dict(
            title="Composite Sentiment Index",
            range=[-1.0, 1.0],
            gridcolor=PALETTE["GRID"],
            zerolinecolor="white",
            zerolinewidth=1.5
        ),
        yaxis2=dict(
            title="Discussion Item Volume",
            overlaying="y",
            side="right",
            showgrid=False
        ),
        xaxis=dict(gridcolor=PALETTE["GRID"])
    )
    return fig


def plot_volume_breakdown(df: pd.DataFrame) -> go.Figure:
    """
    Render a themed donut percentage distribution chart of Bullish, Neutral, and Bearish chatter.
    
    Args:
        df: Scored analytical DataFrame containing 'sentiment_label'.
        
    Returns:
        Plotly Pie/Donut figure.
    """
    if df is None or df.empty or "sentiment_label" not in df.columns:
        return go.Figure()
        
    counts = df["sentiment_label"].value_counts().reset_index()
    counts.columns = ["Sentiment", "Count"]
    
    color_map = {
        "BULLISH": PALETTE["BULLISH"],
        "NEUTRAL": PALETTE["NEUTRAL"],
        "BEARISH": PALETTE["BEARISH"]
    }
    marker_colors = [color_map.get(label, "#9E9E9E") for label in counts["Sentiment"]]
    
    fig = go.Figure(data=[go.Pie(
        labels=counts["Sentiment"],
        values=counts["Count"],
        hole=0.55,
        marker=dict(colors=marker_colors, line=dict(color=PALETTE["BACKGROUND"], width=2)),
        textinfo="label+percent",
        textfont_size=14
    )])
    
    fig.update_layout(
        title="<b>Market Chatter Sentiment Breakdown</b>",
        paper_bgcolor=PALETTE["BACKGROUND"],
        plot_bgcolor=PALETTE["CARD_BG"],
        font=dict(color=PALETTE["TEXT"], family="Inter, sans-serif"),
        showlegend=True,
        margin=dict(l=20, r=20, t=60, b=20)
    )
    return fig
