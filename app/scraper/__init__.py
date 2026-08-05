"""
Scraper package initialization.
Exports core browser control functions, HTML DOM parsing, and scraping orchestrators.
"""

from app.scraper.browser import create_driver, scroll_page, close_driver
from app.scraper.parser import parse_tweet_dom, parse_metric
from app.scraper.scraper import scrape_query, scrape_all

__all__ = [
    "create_driver",
    "scroll_page",
    "close_driver",
    "parse_tweet_dom",
    "parse_metric",
    "scrape_query",
    "scrape_all",
]
