"""
Master execution entry point for AlphaPulse Platform.

Implements single-run linear execution flow:
Scrape Tweets -> Process Data -> Generate Features -> Generate Sentiment -> 
Generate Trading Signals -> Save Parquet -> Launch Dashboard (via subprocess).
No continuously running daemon or unnecessary threading overhead.
"""

import sys
import time
import subprocess
import pandas as pd
from pathlib import Path

from app.utils.config import get_config, ensure_directories
from app.utils.logger import setup_logger, get_logger
from app.scraper.scraper import scrape_all
from app.processing.cleaner import clean_dataframe
from app.processing.deduplicator import remove_duplicates
from app.processing.normalizer import normalize_dataframe
from app.processing.feature_engineering import add_features
from app.analysis.sentiment import compute_composite_sentiment
from app.analysis.signal_generator import generate_signals
from app.storage.repository import save_data, save_signals

logger = get_logger(__name__)


def run_intelligence_pipeline() -> None:
    """
    Execute complete single-run quantitative intelligence pipeline across target Indian equities.
    """
    setup_logger()
    start_time = time.perf_counter()
    logger.info("=" * 70)
    logger.info("STARTING ALPHAPULSE SINGLE-RUN QUANTITATIVE INTELLIGENCE PIPELINE")
    logger.info("=" * 70)
    
    # Step 1: Ensure system storage directories exist
    ensure_directories()
    config = get_config()
    target_queries = config["TARGET_QUERIES"]
    headless = config["SCRAPING"]["HEADLESS_BROWSER"]
    
    # Step 2: Scrape Tweets (with automated demo fallback simulation if rate limits hit)
    logger.info(">>> Step 1/6: Scrape Tweets & Social Discussions across %d targets", len(target_queries))
    raw_records = scrape_all(target_queries=target_queries, headless=headless)
    raw_df = pd.DataFrame(raw_records)
    if not raw_df.empty:
        save_data(raw_df, category="raw", filename="raw_stream.parquet")
        
    # Step 3: Process Data (Clean, Deduplicate, Normalize)
    logger.info(">>> Step 2/6: Process & Scrub Ingested Data")
    clean_df = clean_dataframe(raw_df, text_col="text")
    dedup_df = remove_duplicates(clean_df, id_col="tweet_id", text_col="text")
    norm_df = normalize_dataframe(dedup_df, text_col="text")
    
    # Step 4: Generate Features (Word count, Engagement Velocity) & TF-IDF Keywords
    logger.info(">>> Step 3/6: Generate Quantitative Features & TF-IDF Keywords")
    featured_df = add_features(norm_df, text_col="text")
    
    # Step 5: Generate Composite Sentiment (Finance Lexicon + Engagement Multiplier)
    logger.info(">>> Step 4/6: Generate Composite Sentiment Evaluations")
    scored_df = compute_composite_sentiment(featured_df, text_col="text")
    
    # Step 6: Generate Quantitative Trading Signals & Confidence %
    logger.info(">>> Step 5/6: Generate Quantitative Trading Signals")
    signals = generate_signals(scored_df, query_col="query")
    
    # Step 7: Save Parquet datasets to storage repository
    logger.info(">>> Step 6/6: Persist Datasets & Signals to Columnar Parquet Repository")
    save_data(scored_df, category="processed", filename="latest_data.parquet")
    save_signals(signals, filename="latest_signals.parquet")
    
    elapsed_time = time.perf_counter() - start_time
    total_records = len(scored_df) if not scored_df.empty else 0
    throughput = (total_records / elapsed_time) if elapsed_time > 0 else 0.0
    
    logger.info("=" * 70)
    logger.info("PIPELINE COMPLETED in %.2f seconds | Processed %d records (%.1f rows/sec)", elapsed_time, total_records, throughput)
    logger.info("LAUNCHING ANALYTICS DASHBOARD...")
    logger.info("=" * 70)


def main():
    """Execute single-run pipeline and invoke Streamlit interactive dashboard."""
    # Execute analytical pipeline once per run
    run_intelligence_pipeline()
    
    # Launch interactive Streamlit GUI dashboard
    app_path = Path(__file__).resolve().parent / "dashboard" / "app.py"
    logger.info("Starting Streamlit Web Application -> %s", app_path)
    
    try:
        subprocess.run([sys.executable, "-m", "streamlit", "run", str(app_path)], check=True)
    except KeyboardInterrupt:
        logger.info("Dashboard presentation gracefully terminated by user.")
    except Exception as err:
        logger.error("Error encountered while running dashboard: %s", str(err))


if __name__ == "__main__":
    main()
