# app/validators.py

"""
GitHub Copilot, create function `is_valid_url(url: str) -> bool`
Use `re` or `validators` package to validate correct format.
"""

import re
from urllib.parse import urlparse

def is_valid_url(url: str) -> bool:
    """
    Validate if the given string is a valid URL.
    
    Args:
        url (str): The URL string to validate
        
    Returns:
        bool: True if valid URL, False otherwise
    """
    if not url or not isinstance(url, str):
        return False
    
    # Basic URL pattern regex
    url_pattern = re.compile(
        r'^https?://'  # http:// or https://
        r'(?:(?:[A-Z0-9](?:[A-Z0-9-]{0,61}[A-Z0-9])?\.)+[A-Z]{2,6}\.?|'  # domain...
        r'localhost|'  # localhost...
        r'\d{1,3}\.\d{1,3}\.\d{1,3}\.\d{1,3})'  # ...or ip
        r'(?::\d+)?'  # optional port
        r'(?:/?|[/?]\S+)$', re.IGNORECASE)
    
    # First check with regex
    if not url_pattern.match(url):
        return False
    
    # Additional validation using urlparse
    try:
        result = urlparse(url)
        return all([result.scheme, result.netloc])
    except Exception:
        return False

def validate_url_input(data: dict) -> tuple[bool, str]:
    """
    Validate the input data for URL shortening.
    
    Args:
        data (dict): Input data containing 'url' key
        
    Returns:
        tuple: (is_valid, error_message)
    """
    if not data:
        return False, "Request body is required"
    
    if 'url' not in data:
        return False, "URL field is required"
    
    url = data['url']
    
    if not url:
        return False, "URL cannot be empty"
    
    if not isinstance(url, str):
        return False, "URL must be a string"
    
    if len(url) > 2048:  # Common URL length limit
        return False, "URL is too long (max 2048 characters)"
    
    if not is_valid_url(url):
        return False, "Invalid URL format"
    
    return True, ""
