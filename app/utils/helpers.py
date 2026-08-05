"""
Cross-cutting helper functions for AlphaPulse.

Contains simple utility functions for deterministic SHA-256 hashing and 
Indian Standard Time (IST) timestamp conversions without generic exception wrappers.
"""

import hashlib
from datetime import datetime, timezone
from typing import Optional

try:
    from zoneinfo import ZoneInfo
except ImportError:
    # Fallback if zoneinfo is not available in non-standard environments
    from datetime import timedelta, tzinfo

    class ISTZone(tzinfo):
        def utcoffset(self, dt):
            return timedelta(hours=5, minutes=30)
        def dst(self, dt):
            return timedelta(0)
        def tzname(self, dt):
            return "IST"
    IST = ISTZone()
else:
    IST = ZoneInfo("Asia/Kolkata")


def hash_text(text: str) -> str:
    """
    Generate a deterministic hexadecimal SHA-256 content fingerprint for string deduplication.
    
    Args:
        text: Input discussion text string.
        
    Returns:
        Hexadecimal hash digest string.
    """
    if not isinstance(text, str):
        text = str(text)
    return hashlib.sha256(text.encode("utf-8", errors="ignore")).hexdigest()


def get_ist_now(dt: Optional[datetime] = None) -> str:
    """
    Convert a datetime object (or current system time if None) to an ISO-8601 string
    localized to Indian Standard Time (Asia/Kolkata, UTC+05:30).
    
    Args:
        dt: Optional datetime object to localize. Defaults to current UTC time.
        
    Returns:
        Formatted ISO-8601 string in IST timezone.
    """
    if dt is None:
        dt = datetime.now(timezone.utc)
    elif dt.tzinfo is None:
        dt = dt.replace(tzinfo=timezone.utc)
        
    ist_time = dt.astimezone(IST)
    return ist_time.isoformat()
