"""
High-level scraping orchestrator for AlphaPulse.

Navigates authenticated browser session directly to dynamically encoded X.com search pages,
utilizes explicit WebDriverWait synchronizations, and extracts genuine discussion streams
without synthetic fallback data generation.
"""

import time
import urllib.parse
from typing import List, Dict, Any

from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.common.exceptions import TimeoutException, WebDriverException

from app.scraper.browser import create_driver, scroll_page, close_driver
from app.scraper.parser import parse_tweet_dom
from app.utils.config import get_config
from app.utils.logger import get_logger

logger = get_logger(__name__)


def scrape_query(driver: Any, query: str, limit: int = 30) -> List[Dict[str, Any]]:
    """
    Navigate authenticated session directly to X.com search stream for a target query,
    wait explicitly for tweet DOM hydration, execute scrolling, and return parsed rows.
    
    Args:
        driver: Active authenticated Selenium WebDriver instance.
        query: Search keyword phrase (e.g., '#nifty50', '$RELIANCE', '$INFY').
        limit: Target maximum number of discussion items to collect.
        
    Returns:
        List of scraped tweet metadata dictionaries. Returns an empty list if none found.
    """
    # Dynamically encode search query string (e.g. #nifty50 -> %23nifty50)
    encoded_query = urllib.parse.quote(query)
    search_url = f"https://x.com/search?q={encoded_query}&src=typed_query&f=live"
    
    # Required logging: Current query and Current URL
    logger.info("Current query: %s", query)
    logger.info("Current URL: %s", search_url)
    
    records: List[Dict[str, Any]] = []
    try:
        driver.get(search_url)
        
        # Explicitly wait until X.com tweet article elements materialize in DOM (no blind sleep)
        logger.debug("Waiting explicitly for tweet containers to appear in DOM...")
        WebDriverWait(driver, 15).until(
            EC.presence_of_element_located((By.XPATH, '//article[@data-testid="tweet"]'))
        )
        
        # Execute downward pagination scrolling to fetch historical timeline stream
        cfg = get_config()["SCRAPING"]
        scroll_page(driver, scrolls=cfg.get("SCROLL_ATTEMPTS", 3), pause_time=cfg.get("SCROLL_PAUSE_TIME", 2.0))
        
        # Parse hydrated DOM source
        html_source = driver.page_source
        records = parse_tweet_dom(html_source)
        
        # Enforce batch size limit
        records = records[:limit]
    except TimeoutException:
        logger.warning("Timeout waiting for tweets to appear for query '%s' at URL %s. No tweets found.", query, search_url)
    except WebDriverException as err:
        logger.warning("WebDriver execution exception during scraping query '%s': %s", query, str(err))
    except Exception as err:
        logger.warning("Unexpected failure scraping query '%s': %s", query, str(err))
        
    # Annotate collected records with target search query string
    for rec in records:
        rec["query"] = query
        
    # Required logging: Rows returned
    logger.info("Rows returned for query '%s': %d", query, len(records))
    return records


def scrape_all(target_queries: List[str], headless: bool = True) -> List[Dict[str, Any]]:
    """
    Execute sequential scraping sweep across target queries using a single authenticated browser session.
    No synthetic fallback data is generated if queries yield zero records.
    
    Args:
        target_queries: Catalog of search expressions (e.g. ['#nifty50', '#banknifty', '$RELIANCE']).
        headless: Whether to execute background browser without graphical window.
        
    Returns:
        Consolidated list of raw harvested discussion dictionaries.
    """
    logger.info("Starting authenticated batch scraping across %d queries: %s", len(target_queries), str(target_queries))
    driver = None
    master_list: List[Dict[str, Any]] = []
    
    try:
        # Launch driver reusing authenticated Chrome profile
        driver = create_driver(headless=headless)
        cfg = get_config()["SCRAPING"]
        limit = cfg.get("MAX_ITEMS_PER_QUERY", 30)
        
        for query in target_queries:
            query_records = scrape_query(driver, query, limit=limit)
            if not query_records:
                logger.warning("Zero records found for target query '%s'. Continuing pipeline with available data.", query)
            master_list.extend(query_records)
            time.sleep(1.5)  # Polite delay between query transitions to preserve session health
    except Exception as err:
        logger.error("Critical termination during batch scraping execution: %s", str(err))
    finally:
        close_driver(driver)
        
    logger.info("Authenticated batch scraping complete. Total aggregate rows returned: %d", len(master_list))
    return master_list
