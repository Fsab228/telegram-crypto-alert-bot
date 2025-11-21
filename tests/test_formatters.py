"""
Tests for formatters module.
"""

import pytest
from bot.utils.formatters import (
    format_price_message,
    format_alert_notification,
    format_alerts_list,
    format_history_message
)


class TestFormatPriceMessage:
    """Tests for format_price_message function."""
    
    def test_basic_formatting(self):
        """Test basic price message formatting."""
        message = format_price_message(
            symbol="btc",
            price=50000.0,
            price_changes={
                "1m": 0.5,
                "5m": 1.2,
                "1h": -2.5,
                "24h": 5.0
            }
        )
        
        assert "BTC" in message
        assert "$50,000.00" in message or "50000" in message
        assert "1m" in message
        assert "24h" in message
    
    def test_with_market_cap(self):
        """Test formatting with market cap."""
        message = format_price_message(
            symbol="eth",
            price=3000.0,
            price_changes={"24h": 2.0},
            market_cap=360000000000
        )
        
        assert "ETH" in message
        assert "Market Cap" in message or "market" in message.lower()


class TestFormatAlertNotification:
    """Tests for format_alert_notification function."""
    
    def test_basic_notification(self):
        """Test basic alert notification formatting."""
        message = format_alert_notification(
            symbol="btc",
            price=50000.0,
            change_24h=5.0,
            condition="price>45000",
            alert_id="abc123"
        )
        
        assert "BTC" in message
        assert "Alert Triggered" in message
        assert "abc123" in message
        assert "50000" in message


class TestFormatAlertsList:
    """Tests for format_alerts_list function."""
    
    def test_empty_list(self):
        """Test formatting empty alerts list."""
        message = format_alerts_list([])
        assert "No active alerts" in message
    
    def test_with_alerts(self):
        """Test formatting alerts list."""
        alerts = [
            {
                "alert_id": "abc123",
                "symbol": "btc",
                "condition": "price>50000",
                "created_at": "2024-01-01T00:00:00"
            },
            {
                "alert_id": "def456",
                "symbol": "eth",
                "condition": "pct>-3%:15m",
                "created_at": "2024-01-02T00:00:00"
            }
        ]
        
        message = format_alerts_list(alerts)
        assert "Active Alerts" in message
        assert "abc123" in message
        assert "def456" in message
        assert "BTC" in message
        assert "ETH" in message


class TestFormatHistoryMessage:
    """Tests for format_history_message function."""
    
    def test_basic_history(self):
        """Test basic history message formatting."""
        data = [
            [1000000, 50000, 49000, 49500, 51000],  # [timestamp, open, high, low, close]
            [2000000, 51000, 52000, 50500, 51500]
        ]
        
        message = format_history_message(
            symbol="btc",
            period="1d",
            data=data
        )
        
        assert "BTC" in message
        assert "1d" in message.upper() or "1D" in message
        assert "High" in message or "high" in message.lower()
    
    def test_empty_data(self):
        """Test formatting with empty data."""
        message = format_history_message(
            symbol="btc",
            period="1d",
            data=[]
        )
        
        assert "No data" in message or "No valid data" in message

