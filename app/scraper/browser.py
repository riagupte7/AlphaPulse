"""
Browser management layer for web scraping.

Configures authenticated Selenium Chromium driver sessions using a dedicated local
project profile (`./browser_profile/`) to preserve cookies and authentication without
conflicting with personal system browser locks or automating logins.
"""

import time
import random
from pathlib import Path
from typing import Optional
from selenium import webdriver
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.chrome.service import Service
from webdriver_manager.chrome import ChromeDriverManager

from app.utils.logger import get_logger

logger = get_logger(__name__)

# Dedicated local browser profile directory within project root
ROOT_DIR = Path(__file__).resolve().parent.parent.parent
PROFILE_DIR = ROOT_DIR / "browser_profile"
AUTH_MARKER = PROFILE_DIR / ".initial_auth_completed"


def _build_chrome_options(profile_path: Path, headless: bool = True) -> Options:
    """
    Assemble ChromeOptions configured with custom profile path and automation stealth flags.
    """
    options = Options()
    
    # Enforce dedicated local user data directory (never use personal system Chrome profiles)
    options.add_argument(f"--user-data-dir={str(profile_path.resolve())}")
    
    if headless:
        options.add_argument("--headless=new")
        
    # Standard runtime stability and memory efficiency flags
    options.add_argument("--no-sandbox")
    options.add_argument("--disable-dev-shm-usage")
    options.add_argument("--disable-gpu")
    options.add_argument("--disable-notifications")
    options.add_argument("--remote-allow-origins=*")
    options.add_argument("--window-size=1920,1080")
    
    # Automation stealth settings to reduce bot challenges on X.com
    options.add_argument("--disable-blink-features=AutomationControlled")
    options.add_experimental_option("excludeSwitches", ["enable-automation", "enable-logging"])
    options.add_experimental_option("useAutomationExtension", False)
    return options


def _execute_first_run_interactive_login() -> None:
    """
    Handle initial setup by opening Chrome in headed mode, directing the user to X.com login,
    and pausing until the user manually closes the browser window after authenticating.
    """
    logger.info("=" * 75)
    logger.info("FIRST LAUNCH DETECTED: DEDICATED BROWSER PROFILE SETUP")
    logger.info("1. Chrome will open automatically in HEADED mode to https://x.com/login")
    logger.info("2. Please manually log into your X account in the browser window.")
    logger.info("3. When authentication is finished, MANUALLY CLOSE the Chrome window.")
    logger.info("AlphaPulse will automatically preserve cookies for all future runs!")
    logger.info("=" * 75)
    
    PROFILE_DIR.mkdir(parents=True, exist_ok=True)
    options = _build_chrome_options(PROFILE_DIR, headless=False)
    service = Service(ChromeDriverManager().install())
    
    auth_driver = webdriver.Chrome(service=service, options=options)
    auth_driver.get("https://x.com/login")
    
    # Pause execution and poll browser availability until user manually terminates Chrome window
    logger.info("Waiting for user to authenticate and close browser window...")
    while True:
        try:
            _ = auth_driver.title
            time.sleep(1.0)
        except Exception:
            # Window was manually closed by the user
            break
            
    logger.info("Browser window closed. Saving session authentication marker to profile...")
    AUTH_MARKER.touch(exist_ok=True)
    # Give OS filesystem buffer time to release database locks and flush cookie storage
    time.sleep(2.0)


def create_driver(headless: bool = True) -> webdriver.Chrome:
    """
    Initialize Selenium Chrome WebDriver utilizing local project profile (`./browser_profile/`).
    Triggers an interactive headed manual login flow on first run, and automatically reuses 
    preserved authentication cookies on all subsequent runs.
    
    Args:
        headless: Whether to execute browser in background without visible window.
        
    Returns:
        Configured selenium.webdriver.Chrome instance.
    """
    # Verify if first-run authentication has been completed
    if not AUTH_MARKER.exists():
        _execute_first_run_interactive_login()
        
    logger.info("Initializing Selenium Chrome WebDriver with dedicated profile (headless=%s)...", headless)
    options = _build_chrome_options(PROFILE_DIR, headless=headless)
    service = Service(ChromeDriverManager().install())
    
    try:
        driver = webdriver.Chrome(service=service, options=options)
        driver.set_page_load_timeout(35)
        logger.info("Dedicated browser profile session connected and ready for scraping.")
        return driver
    except Exception as err:
        logger.error(
            "Failed to launch Chrome with dedicated profile at '%s': %s", 
            str(PROFILE_DIR), str(err)
        )
        raise


def scroll_page(driver: webdriver.Chrome, scrolls: int = 3, pause_time: float = 2.0) -> int:
    """
    Execute downward JavaScript pagination scrolls to load historical timeline items into DOM.
    
    Args:
        driver: Active Selenium Chromium WebDriver instance.
        scrolls: Target maximum number of downward scroll repetitions.
        pause_time: Seconds to pause between scrolls for DOM hydration.
        
    Returns:
        Number of scroll actions successfully completed.
    """
    logger.debug("Executing %d downward pagination scrolls (pause=%.1fs)...", scrolls, pause_time)
    completed_scrolls = 0
    
    for i in range(scrolls):
        try:
            driver.execute_script("window.scrollTo(0, document.body.scrollHeight);")
            time.sleep(pause_time + random.uniform(0.2, 0.8))  # Randomized jitter to resist bot detection
            completed_scrolls += 1
        except Exception as err:
            logger.warning("Scroll step %d failed: %s", i + 1, str(err))
            break
            
    return completed_scrolls


def close_driver(driver: Optional[webdriver.Chrome]) -> None:
    """
    Safely terminate Chromium WebDriver processes and unlock profile directory files.
    
    Args:
        driver: Active Selenium WebDriver instance to shut down.
    """
    if driver is not None:
        try:
            logger.info("Closing Chromium WebDriver process and releasing profile locks...")
            driver.quit()
        except Exception as err:
            logger.warning("Error encountered while quitting driver: %s", str(err))
