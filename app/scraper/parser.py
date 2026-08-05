"""
HTML DOM Parser for current X.com social discussion feeds.

Extracts rich tweet metadata (username, timestamps, text, hashtags, mentions,
and interaction counts) from raw HTML while filtering out ads and promoted posts.
"""

import re
import uuid
from typing import List, Dict, Any
from bs4 import BeautifulSoup

from app.utils.logger import get_logger
from app.utils.helpers import get_ist_now

logger = get_logger(__name__)


def parse_metric(metric_str: str) -> int:
    """
    Convert string social metrics (e.g. '1.2K', '15M', '45') into integers.
    Handles missing or malformed values gracefully by returning 0.
    
    Args:
        metric_str: Raw numeric string extracted from DOM button text or attributes.
        
    Returns:
        Converted integer representation.
    """
    if not metric_str or not isinstance(metric_str, str):
        return 0
        
    # Keep only digits, decimals, and scale multipliers
    clean_str = re.sub(r"[^\d\.KkMmBbn]", "", metric_str.strip().upper())
    if not clean_str:
        return 0
        
    try:
        if clean_str.endswith("K"):
            return int(float(clean_str[:-1]) * 1_000)
        elif clean_str.endswith("M"):
            return int(float(clean_str[:-1]) * 1_000_000)
        elif clean_str.endswith("B"):
            return int(float(clean_str[:-1]) * 1_000_000_000)
        else:
            return int(float(clean_str))
    except (ValueError, TypeError):
        return 0


def _is_promoted_post(article_node: Any) -> bool:
    """
    Detect if an article DOM element represents an advertisement or promoted post.
    X.com promoted posts contain specific span text ('Ad', 'Promoted') or sponsored indicator markers.
    """
    try:
        # Check span labels within article for ad markers
        for span in article_node.find_all("span"):
            text = span.get_text(strip=True).lower()
            if text in ("ad", "promoted", "sponsored"):
                return True
        # Check SVG icons or aria-labels explicitly flagging ads
        ad_elements = article_node.find_all(attrs={"data-testid": re.compile(r"(promoted|sponsored)", re.I)})
        if ad_elements:
            return True
    except Exception:
        pass
    return False


def parse_tweet_dom(html_source: str) -> List[Dict[str, Any]]:
    """
    Parse current X.com HTML DOM strings to extract discussion records.
    Filters out promoted ads and empty entries while logging discovered and parsed totals.
    
    Args:
        html_source: Raw string HTML document captured from active browser session.
        
    Returns:
        List of structured dictionary mappings containing complete tweet metadata.
    """
    soup = BeautifulSoup(html_source, "html.parser")
    records: List[Dict[str, Any]] = []
    
    # Target X.com tweet container nodes
    articles = soup.find_all("article", attrs={"data-testid": "tweet"})
    logger.info("Tweets discovered in current page DOM: %d", len(articles))
    
    for idx, article in enumerate(articles):
        try:
            # Skip promoted posts and advertisements
            if _is_promoted_post(article):
                logger.debug("Skipped promoted advertisement article at node %d", idx)
                continue
                
            # Extract main discussion text
            text_node = article.find(attrs={"data-testid": "tweetText"})
            text_content = text_node.get_text(separator=" ", strip=True) if text_node else ""
            
            # Skip empty or negligible tweets
            if not text_content or len(text_content) < 3:
                continue
                
            # Extract Username / Handle (e.g., @MumbaiTrader)
            username = "Anonymous"
            user_block = article.find(attrs={"data-testid": "User-Name"})
            if user_block:
                # Find text token matching @handle syntax
                matches = re.findall(r"@[A-Za-z0-9_]+", user_block.get_text(separator=" ", strip=True))
                if matches:
                    username = matches[0]
            elif article.find(string=re.compile(r"^@[A-Za-z0-9_]+")):
                match_str = article.find(string=re.compile(r"^@[A-Za-z0-9_]+"))
                if match_str:
                    username = match_str.strip()
                    
            # Extract Timestamp (defaults to current IST if time element missing)
            timestamp = get_ist_now()
            time_tag = article.find("time")
            if time_tag and time_tag.get("datetime"):
                timestamp = time_tag["datetime"]
                
            # Extract Hashtags and Mentions from text
            hashtags = re.findall(r"#[A-Za-z0-9_]+", text_content)
            mentions = re.findall(r"@[A-Za-z0-9_]+", text_content)
            
            # Extract Social Interaction Metrics (Reply, Repost/Retweet, Like, View)
            reply_count = 0
            repost_count = 0
            like_count = 0
            view_count = 0
            
            reply_node = article.find(attrs={"data-testid": "reply"})
            if reply_node:
                reply_count = parse_metric(reply_node.get_text())
                
            repost_node = article.find(attrs={"data-testid": re.compile(r"^(re|unre)tweet$")})
            if repost_node:
                repost_count = parse_metric(repost_node.get_text())
                
            like_node = article.find(attrs={"data-testid": re.compile(r"^(like|unlike)$")})
            if like_node:
                like_count = parse_metric(like_node.get_text())
                
            view_node = article.find(attrs={"data-testid": "analyticsButton"}) or \
                        article.find(attrs={"aria-label": re.compile(r"views", re.I)})
            if view_node:
                view_count = parse_metric(view_node.get_text())
                if view_count == 0 and view_node.get("aria-label"):
                    view_count = parse_metric(view_node["aria-label"])
                    
            # Derive deterministic unique tweet identifier
            tweet_id = str(uuid.uuid4())
            status_link = article.find("a", href=re.compile(r"/status/\d+"))
            if status_link and status_link.get("href"):
                parts = status_link["href"].split("/status/")
                if len(parts) > 1:
                    tweet_id = parts[1].split("/")[0].split("?")[0]
                    
            # Assemble output record containing requested keys and downstream compatibility bindings
            record = {
                "tweet_id": tweet_id,
                "username": username,
                "author": username,           # Preserved for downstream cleaners/dashboard compatibility
                "timestamp": timestamp,
                "text": text_content,         # Mapped as tweet text
                "hashtags": hashtags,
                "mentions": mentions,
                "reply_count": reply_count,
                "replies": reply_count,       # Preserved for feature engineering compatibility
                "repost_count": repost_count,
                "retweets": repost_count,     # Preserved for feature engineering compatibility
                "like_count": like_count,
                "likes": like_count,          # Preserved for feature engineering compatibility
                "view_count": view_count,
                "views": view_count
            }
            records.append(record)
        except Exception as err:
            logger.debug("Skipped unparseable DOM article node %d: %s", idx, str(err))
            continue
            
    logger.info("Tweets parsed successfully (filtered out ads and empty items): %d", len(records))
    return records
