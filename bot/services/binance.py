"""
Binance API service (optional, for additional data).
"""

import aiohttp
from typing import Optional, Dict
from loguru import logger
from bot.config import Config


class BinanceService:
    """Service for interacting with Binance API."""
    
    def __init__(self):
        self.base_url = Config.BINANCE_BASE_URL
        self.api_key = Config.BINANCE_API_KEY
        self.api_secret = Config.BINANCE_API_SECRET
        self.session: Optional[aiohttp.ClientSession] = None
    
    async def _get_session(self) -> aiohttp.ClientSession:
        """Get or create aiohttp session."""
        if self.session is None or self.session.closed:
            headers = {}
            if self.api_key:
                headers["X-MBX-APIKEY"] = self.api_key
            
            self.session = aiohttp.ClientSession(
                headers=headers,
                timeout=aiohttp.ClientTimeout(total=10)
            )
        return self.session
    
    async def close(self):
        """Close aiohttp session."""
        if self.session and not self.session.closed:
            await self.session.close()
    
    async def get_price(self, symbol: str) -> Optional[float]:
        """
        Get current price from Binance.
        
        Args:
            symbol: Trading pair (e.g., 'BTCUSDT')
        
        Returns:
            Current price or None if error
        """
        try:
            session = await self._get_session()
            url = f"{self.base_url}/ticker/price"
            
            params = {"symbol": symbol.upper()}
            
            async with session.get(url, params=params) as response:
                if response.status == 200:
                    data = await response.json()
                    return float(data.get("price", 0))
                else:
                    logger.error(f"Binance API error: {response.status}")
                    return None
        
        except Exception as e:
            logger.error(f"Error fetching Binance price for {symbol}: {e}")
            return None
    
    async def get_24h_ticker(self, symbol: str) -> Optional[Dict]:
        """
        Get 24h ticker statistics.
        
        Args:
            symbol: Trading pair
        
        Returns:
            Dict with ticker data or None if error
        """
        try:
            session = await self._get_session()
            url = f"{self.base_url}/ticker/24hr"
            
            params = {"symbol": symbol.upper()}
            
            async with session.get(url, params=params) as response:
                if response.status == 200:
                    data = await response.json()
                    return {
                        "price": float(data.get("lastPrice", 0)),
                        "change_24h": float(data.get("priceChangePercent", 0)),
                        "high": float(data.get("highPrice", 0)),
                        "low": float(data.get("lowPrice", 0)),
                        "volume": float(data.get("volume", 0))
                    }
                else:
                    logger.error(f"Binance API error: {response.status}")
                    return None
        
        except Exception as e:
            logger.error(f"Error fetching Binance ticker for {symbol}: {e}")
            return None

