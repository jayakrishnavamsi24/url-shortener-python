# app/storage.py

"""
GitHub Copilot, use a global dictionary to store:
- short_code -> { 'url': ..., 'created_at': ..., 'clicks': ... }
Functions to:
- create_short_code(url)
- get_url(short_code)
- increment_click(short_code)
- get_stats(short_code)
"""

import string
import random
import threading
from datetime import datetime
from typing import Dict, Optional

# Global in-memory storage
_url_storage: Dict[str, Dict] = {}
_storage_lock = threading.Lock()

def generate_short_code() -> str:
    """Generate a unique 6-character alphanumeric short code."""
    characters = string.ascii_letters + string.digits
    return ''.join(random.choice(characters) for _ in range(6))

def create_short_code(url: str) -> str:
    """
    Create a new short code for the given URL.
    Returns the generated short code.
    """
    with _storage_lock:
        # Generate a unique short code (retry if collision)
        max_retries = 10
        for _ in range(max_retries):
            short_code = generate_short_code()
            if short_code not in _url_storage:
                break
        else:
            # If we couldn't generate a unique code after max_retries
            raise RuntimeError("Unable to generate unique short code")
        
        # Store the URL data
        _url_storage[short_code] = {
            'url': url,
            'created_at': datetime.now().isoformat(),
            'clicks': 0
        }
        
        return short_code

def get_url(short_code: str) -> Optional[str]:
    """
    Get the original URL for the given short code.
    Returns None if short code doesn't exist.
    """
    with _storage_lock:
        data = _url_storage.get(short_code)
        return data['url'] if data else None

def increment_click(short_code: str) -> bool:
    """
    Increment the click count for the given short code.
    Returns True if successful, False if short code doesn't exist.
    """
    with _storage_lock:
        if short_code in _url_storage:
            _url_storage[short_code]['clicks'] += 1
            return True
        return False

def get_stats(short_code: str) -> Optional[Dict]:
    """
    Get statistics for the given short code.
    Returns dict with url, clicks, created_at or None if not found.
    """
    with _storage_lock:
        return _url_storage.get(short_code)

def get_all_urls() -> Dict[str, Dict]:
    """Get all stored URLs (for testing purposes)."""
    with _storage_lock:
        return _url_storage.copy()

def clear_storage() -> None:
    """Clear all stored URLs (for testing purposes)."""
    with _storage_lock:
        _url_storage.clear()
