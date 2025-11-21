"""
Tests for validators module.
"""

import pytest
from bot.utils.validators import (
    validate_symbol,
    parse_alert_condition,
    validate_alert_condition,
    validate_period
)


class TestValidateSymbol:
    """Tests for validate_symbol function."""
    
    def test_valid_symbols(self):
        """Test valid cryptocurrency symbols."""
        assert validate_symbol("btc") is True
        assert validate_symbol("ETH") is True
        assert validate_symbol("solana") is True
        assert validate_symbol("USDT") is True
    
    def test_invalid_symbols(self):
        """Test invalid symbols."""
        assert validate_symbol("") is False
        assert validate_symbol("btc-eth") is False
        assert validate_symbol("btc_eth") is False
        assert validate_symbol("btc.eth") is False
        assert validate_symbol("a" * 11) is False  # Too long


class TestParseAlertCondition:
    """Tests for parse_alert_condition function."""
    
    def test_price_conditions(self):
        """Test price-based conditions."""
        result = parse_alert_condition("price<60000")
        assert result is not None
        assert result[0] == "price"
        assert result[1] == "<"
        assert result[2] == 60000.0
        assert result[3] is None
        
        result = parse_alert_condition("price>65000")
        assert result is not None
        assert result[0] == "price"
        assert result[1] == ">"
        assert result[2] == 65000.0
    
    def test_percentage_conditions(self):
        """Test percentage-based conditions."""
        result = parse_alert_condition("pct>-3%:15m")
        assert result is not None
        assert result[0] == "pct"
        assert result[1] == ">"
        assert result[2] == -3.0
        assert result[3] == "15m"
        
        result = parse_alert_condition("pct<2%:1h")
        assert result is not None
        assert result[0] == "pct"
        assert result[1] == "<"
        assert result[2] == 2.0
        assert result[3] == "1h"
    
    def test_simple_percentage(self):
        """Test simplified percentage condition."""
        result = parse_alert_condition("pct>-3%")
        assert result is not None
        assert result[0] == "pct"
        assert result[3] == "15m"  # Default time period
    
    def test_invalid_conditions(self):
        """Test invalid condition formats."""
        assert parse_alert_condition("invalid") is None
        assert parse_alert_condition("price") is None
        assert parse_alert_condition("pct>") is None


class TestValidateAlertCondition:
    """Tests for validate_alert_condition function."""
    
    def test_valid_conditions(self):
        """Test valid alert conditions."""
        valid, error = validate_alert_condition("price<60000")
        assert valid is True
        assert error is None
        
        valid, error = validate_alert_condition("pct>-3%:15m")
        assert valid is True
        assert error is None
    
    def test_invalid_conditions(self):
        """Test invalid alert conditions."""
        valid, error = validate_alert_condition("")
        assert valid is False
        assert error is not None
        
        valid, error = validate_alert_condition("invalid")
        assert valid is False
        assert error is not None
        
        valid, error = validate_alert_condition("a" * 51)  # Too long
        assert valid is False
        assert error is not None


class TestValidatePeriod:
    """Tests for validate_period function."""
    
    def test_valid_periods(self):
        """Test valid periods."""
        assert validate_period("1d") is True
        assert validate_period("7d") is True
        assert validate_period("30d") is True
        assert validate_period("1D") is True  # Case insensitive
    
    def test_invalid_periods(self):
        """Test invalid periods."""
        assert validate_period("1h") is False
        assert validate_period("1w") is False
        assert validate_period("") is False
        assert validate_period("invalid") is False

