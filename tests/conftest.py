"""
Pytest configuration and fixtures.
"""

import pytest
import asyncio
from unittest.mock import AsyncMock, MagicMock


@pytest.fixture(scope="session")
def event_loop():
    """Create an instance of the default event loop for the test session."""
    loop = asyncio.get_event_loop_policy().new_event_loop()
    yield loop
    loop.close()


@pytest.fixture
def mock_redis():
    """Mock Redis client."""
    redis = AsyncMock()
    redis.get = AsyncMock(return_value=None)
    redis.setex = AsyncMock()
    redis.sadd = AsyncMock()
    redis.smembers = AsyncMock(return_value=set())
    redis.delete = AsyncMock()
    redis.srem = AsyncMock()
    redis.scan_iter = AsyncMock()
    redis.ping = AsyncMock()
    redis.close = AsyncMock()
    return redis


@pytest.fixture
def mock_coingecko():
    """Mock CoinGecko service."""
    service = MagicMock()
    service.get_price = AsyncMock(return_value={
        "price": 50000.0,
        "market_cap": 1000000000000,
        "volume_24h": 50000000000,
        "change_24h": 5.0,
        "last_updated": 1000000000
    })
    service.get_price_changes = AsyncMock(return_value={
        "1m": 0.5,
        "5m": 1.2,
        "1h": -2.5,
        "24h": 5.0
    })
    service.get_ohlc = AsyncMock(return_value=[
        [1000000, 50000, 51000, 49000, 50500]
    ])
    service.close = AsyncMock()
    return service

