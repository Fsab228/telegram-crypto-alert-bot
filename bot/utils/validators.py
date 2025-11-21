"""
Validation utilities for user input.
"""

import re
from typing import Optional, Tuple


def validate_symbol(symbol: str) -> bool:
    """
    Validate cryptocurrency symbol.
    
    Args:
        symbol: Symbol to validate
    
    Returns:
        True if valid, False otherwise
    """
    if not symbol or len(symbol) > 10:
        return False
    # Allow alphanumeric and common symbols
    return bool(re.match(r'^[A-Za-z0-9]+$', symbol))


def parse_alert_condition(condition: str) -> Optional[Tuple[str, str, float, Optional[str]]]:
    """
    Parse alert condition string.
    
    Supported formats:
    - pct>-3%:15m  (percentage change greater than -3% in 15 minutes)
    - pct<2%:1h    (percentage change less than 2% in 1 hour)
    - price<60000  (price less than 60000)
    - price>65000  (price greater than 65000)
    
    Args:
        condition: Condition string
    
    Returns:
        Tuple of (type, operator, value, time_period) or None if invalid
    """
    condition = condition.strip().lower()
    
    # Price condition: price<60000 or price>65000
    price_match = re.match(r'price\s*([<>])\s*([\d.]+)', condition)
    if price_match:
        operator = price_match.group(1)
        value = float(price_match.group(2))
        return ("price", operator, value, None)
    
    # Percentage condition: pct>-3%:15m or pct<2%:1h
    pct_match = re.match(r'pct\s*([<>])\s*([\d.-]+)%\s*:?\s*(\d+[mhd]?)', condition)
    if pct_match:
        operator = pct_match.group(1)
        value = float(pct_match.group(2))
        time_period = pct_match.group(3)
        return ("pct", operator, value, time_period)
    
    # Simplified percentage: pct>-3% (defaults to 15m)
    pct_simple_match = re.match(r'pct\s*([<>])\s*([\d.-]+)%', condition)
    if pct_simple_match:
        operator = pct_simple_match.group(1)
        value = float(pct_simple_match.group(2))
        return ("pct", operator, value, "15m")
    
    return None


def validate_alert_condition(condition: str) -> Tuple[bool, Optional[str]]:
    """
    Validate alert condition and return error message if invalid.
    
    Args:
        condition: Condition string to validate
    
    Returns:
        Tuple of (is_valid, error_message)
    """
    if not condition or len(condition) > 50:
        return False, "Condition is too long or empty"
    
    parsed = parse_alert_condition(condition)
    if parsed is None:
        return False, (
            "Invalid condition format. Examples:\n"
            "• pct>-3%:15m (percentage change)\n"
            "• price<60000 (price threshold)\n"
            "• pct<2%:1h (percentage in time period)"
        )
    
    return True, None


def validate_period(period: str) -> bool:
    """
    Validate history period.
    
    Args:
        period: Period string (1d, 7d, 30d)
    
    Returns:
        True if valid, False otherwise
    """
    return period.lower() in ["1d", "7d", "30d"]

