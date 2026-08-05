"""
High-level scraping orchestrator for AlphaPulse.

Navigates authenticated browser session directly to dynamically encoded X.com search pages,
utilizes explicit WebDriverWait synchronizations, and extracts genuine discussion streams
without synthetic fallback data generation.
"""

import time
import random
import urllib.parse
from datetime import datetime, timedelta, timezone
from typing import List, Dict, Any, Optional, Set

from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.common.exceptions import TimeoutException, WebDriverException

from app.scraper.browser import create_driver, scroll_page, close_driver
from app.scraper.parser import parse_tweet_dom
from app.utils.config import get_config
from app.utils.logger import get_logger

logger = get_logger(__name__)


def scrape_query(
    driver: Any,
    query: str,
    limit: int = 350,
    seen_ids: Optional[Set[str]] = None,
    total_target: int = 2000,
) -> List[Dict[str, Any]]:
    """
    Navigate authenticated session directly to X.com search stream for a target query,
    enforce last 24-hour filtering, execute progressive infinite scrolling, and keep a
    running unique count to prevent early stopping.
    
    Args:
        driver: Active authenticated Selenium WebDriver instance.
        query: Search keyword phrase (e.g., '#nifty50', '$RELIANCE', '$INFY').
        limit: Target maximum number of discussion items to collect for this query.
        seen_ids: Global set of seen unique tweet IDs across all queries in current run.
        total_target: Global unique target count (approx 2000) across all queries.
        
    Returns:
        List of scraped tweet metadata dictionaries. Returns an empty list if none found.
    """
    if seen_ids is None:
        seen_ids = set()
        
    # Enforce last 24-hour temporal filtering via X search syntax (since:YYYY-MM-DD)
    yesterday_str = (datetime.now(timezone.utc) - timedelta(days=1)).strftime("%Y-%m-%d")
    full_query = f"{query} since:{yesterday_str}" if "since:" not in query else query
    
    # Dynamically encode search query string (e.g. #nifty50 -> %23nifty50)
    encoded_query = urllib.parse.quote(full_query)
    search_url = f"https://x.com/search?q={encoded_query}&src=typed_query&f=live"
    
    # Required logging: Current query and Current URL
    logger.info("Current query: %s", query)
    logger.info("Current URL: %s", search_url)
    
    records: List[Dict[str, Any]] = []
    cfg = get_config()["SCRAPING"]
    max_scrolls = cfg.get("SCROLL_ATTEMPTS", 100)
    pause_time = cfg.get("SCROLL_PAUSE_TIME", 2.5)
    max_no_new_scrolls = cfg.get("MAX_NO_NEW_SCROLLS", 4)
    consecutive_no_new = 0
    
    try:
        driver.get(search_url)
        
        # Explicitly wait until X.com tweet article elements materialize in DOM (no blind sleep)
        logger.debug("Waiting explicitly for tweet containers to appear in DOM...")
        WebDriverWait(driver, 15).until(
            EC.presence_of_element_located((By.XPATH, '//article[@data-testid="tweet"]'))
        )
        
        # Progressive infinite scroll & extraction loop
        for scroll_step in range(max_scrolls):
            html_source = driver.page_source
            batch_records = parse_tweet_dom(html_source)
            new_items_in_step = 0
            
            for item in batch_records:
                tid = str(item.get("tweet_id") or item.get("text", "")[:50])
                if tid and tid not in seen_ids:
                    seen_ids.add(tid)
                    item["query"] = query
                    records.append(item)
                    new_items_in_step += 1
                    
                    if len(records) >= limit or len(seen_ids) >= total_target:
                        break
                        
            if len(records) >= limit or len(seen_ids) >= total_target:
                logger.info("Target threshold reached for query '%s' (%d items, %d global unique). Terminating scroll loop.", query, len(records), len(seen_ids))
                break
                
            if new_items_in_step == 0:
                consecutive_no_new += 1
                logger.debug("Scroll step %d/%d yielded 0 new unique items (consecutive zero-yield scrolls: %d/%d).", scroll_step + 1, max_scrolls, consecutive_no_new, max_no_new_scrolls)
                if consecutive_no_new >= max_no_new_scrolls:
                    logger.info("Multiple consecutive scrolls produced zero new tweets for query '%s'. No additional tweets can be loaded.", query)
                    break
            else:
                consecutive_no_new = 0
                
            # Execute downward pagination scrolling to fetch historical timeline stream
            driver.execute_script("window.scrollTo(0, document.body.scrollHeight);")
            time.sleep(pause_time + random.uniform(0.3, 0.9))  # Randomized jitter to preserve session and await DOM hydration
            
    except TimeoutException:
        logger.warning("Timeout waiting for tweets to appear for query '%s' at URL %s. No tweets found.", query, search_url)
    except WebDriverException as err:
        logger.warning("WebDriver execution exception during scraping query '%s': %s", query, str(err))
    except Exception as err:
        logger.warning("Unexpected failure scraping query '%s': %s", query, str(err))
        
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
    seen_total_ids: Set[str] = set()
    
    try:
        # Launch driver reusing authenticated Chrome profile
        driver = create_driver(headless=headless)
        cfg = get_config()["SCRAPING"]
        limit_per_query = cfg.get("MAX_ITEMS_PER_QUERY", 350)
        total_target = cfg.get("TOTAL_TARGET_ITEMS", 2000)
        
        for query in target_queries:
            if len(seen_total_ids) >= total_target:
                logger.info("Global collection target of ~%d unique tweets achieved (%d total unique). Stopping search sweep.", total_target, len(seen_total_ids))
                break
                
            query_records = scrape_query(
                driver, 
                query, 
                limit=limit_per_query, 
                seen_ids=seen_total_ids, 
                total_target=total_target
            )
            if not query_records:
                logger.warning("Zero records found for target query '%s'. Continuing pipeline with available data.", query)
            master_list.extend(query_records)
            logger.info("Running global count of unique tweets collected so far: %d / %d target", len(seen_total_ids), total_target)
            time.sleep(1.5 + random.uniform(0.3, 1.2))  # Randomized polite jitter between query transitions
    except Exception as err:
        logger.error("Critical termination during batch scraping execution: %s", str(err))
    finally:
        close_driver(driver)
        
    logger.info("Authenticated batch scraping complete. Total aggregate rows returned: %d", len(master_list))
    return master_list
