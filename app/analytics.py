# app/analytics.py

"""
GitHub Copilot, create helpers to:
- get current timestamp
- track click counts
"""

from datetime import datetime
from typing import Dict, Any

def get_current_timestamp() -> str:
    """
    Get the current timestamp in ISO format.
    
    Returns:
        str: Current timestamp in ISO format
    """
    return datetime.now().isoformat()

def format_stats_response(stats_data: Dict[str, Any]) -> Dict[str, Any]:
    """
    Format the statistics data for API response.
    
    Args:
        stats_data: Raw stats data from storage
        
    Returns:
        dict: Formatted response data
    """
    if not stats_data:
        return None
    
    return {
        "url": stats_data["url"],
        "clicks": stats_data["clicks"],
        "created_at": stats_data["created_at"]
    }

def create_shorten_response(short_code: str, base_url: str = "http://localhost:5000") -> Dict[str, str]:
    """
    Create the response for URL shortening.
    
    Args:
        short_code: The generated short code
        base_url: The base URL for the service
        
    Returns:
        dict: Response containing short_code and short_url
    """
    return {
        "short_code": short_code,
        "short_url": f"{base_url}/{short_code}"
    }

def create_error_response(message: str, status_code: int = 400) -> tuple[Dict[str, str], int]:
    """
    Create a standardized error response.
    
    Args:
        message: Error message
        status_code: HTTP status code
        
    Returns:
        tuple: (error_dict, status_code)
    """
    return {"error": message}, status_code

def create_success_response(data: Dict[str, Any], status_code: int = 200) -> tuple[Dict[str, Any], int]:
    """
    Create a standardized success response.
    
    Args:
        data: Response data
        status_code: HTTP status code
        
    Returns:
        tuple: (response_dict, status_code)
    """
    return data, status_code
