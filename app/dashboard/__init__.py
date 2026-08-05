"""
Dashboard presentation package initialization.
Exports stateless Plotly chart creators and Streamlit widget rendering components.
"""

from app.dashboard.charts import plot_sentiment_momentum, plot_volume_breakdown
from app.dashboard.components import render_header, render_kpi_cards, render_data_table

__all__ = [
    "plot_sentiment_momentum",
    "plot_volume_breakdown",
    "render_header",
    "render_kpi_cards",
    "render_data_table",
]
