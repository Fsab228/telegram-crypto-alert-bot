"""
CoinGecko API service for cryptocurrency data.
"""

import aiohttp
from typing import Optional, Dict, List
from loguru import logger
from bot.config import Config


class CoinGeckoService:
    """Service for interacting with CoinGecko API."""
    
    def __init__(self):
        self.base_url = Config.COINGECKO_BASE_URL
        self.api_key = Config.COINGECKO_API_KEY
        self.session: Optional[aiohttp.ClientSession] = None
    
    async def _get_session(self) -> aiohttp.ClientSession:
        """Get or create aiohttp session."""
        if self.session is None or self.session.closed:
            headers = {}
            if self.api_key:
                headers["x-cg-pro-api-key"] = self.api_key
            
            self.session = aiohttp.ClientSession(
                headers=headers,
                timeout=aiohttp.ClientTimeout(total=10)
            )
        return self.session
    
    async def close(self):
        """Close aiohttp session."""
        if self.session and not self.session.closed:
            await self.session.close()
    
    async def get_price(
        self,
        symbol: str,
        vs_currency: str = "usd"
    ) -> Optional[Dict]:
        """
        Get current price for a cryptocurrency.
        
        Args:
            symbol: Cryptocurrency symbol (e.g., 'btc', 'eth')
            vs_currency: Currency to compare against (default: 'usd')
        
        Returns:
            Dict with price data or None if error
        """
        try:
            session = await self._get_session()
            url = f"{self.base_url}/simple/price"
            
            params = {
                "ids": symbol.lower(),
                "vs_currencies": vs_currency,
                "include_market_cap": "true",
                "include_24hr_vol": "true",
                "include_24hr_change": "true",
                "include_last_updated_at": "true"
            }
            
            async with session.get(url, params=params) as response:
                if response.status == 200:
                    data = await response.json()
                    coin_data = data.get(symbol.lower())
                    if coin_data:
                        return {
                            "price": coin_data.get(f"{vs_currency}", 0),
                            "market_cap": coin_data.get(f"{vs_currency}_market_cap", 0),
                            "volume_24h": coin_data.get(f"{vs_currency}_24h_vol", 0),
                            "change_24h": coin_data.get(f"{vs_currency}_24h_change", 0),
                            "last_updated": coin_data.get("last_updated_at", 0)
                        }
                else:
                    logger.error(f"CoinGecko API error: {response.status}")
                    return None
        
        except Exception as e:
            logger.error(f"Error fetching price for {symbol}: {e}")
            return None
    
    async def get_price_changes(
        self,
        symbol: str,
        vs_currency: str = "usd"
    ) -> Optional[Dict[str, float]]:
        """
        Get price changes for different time periods.
        
        Args:
            symbol: Cryptocurrency symbol
            vs_currency: Currency to compare against
        
        Returns:
            Dict with keys '1m', '5m', '1h', '24h' and percentage values
        """
        try:
            session = await self._get_session()
            
            # Get current price
            current_data = await self.get_price(symbol, vs_currency)
            if not current_data:
                return None
            
            current_price = current_data["price"]
            
            # Get historical prices for different periods
            url = f"{self.base_url}/coins/{symbol.lower()}/market_chart"
            
            changes = {}
            
            # 24h change from current data
            changes["24h"] = current_data.get("change_24h", 0)
            
            # For 1m, 5m, 1h we need to calculate from historical data
            # Note: CoinGecko free tier has rate limits, so we'll use approximate values
            # For production, consider using WebSocket or paid API
            
            # Get 1h data
            params_1h = {
                "vs_currency": vs_currency,
                "days": "1",
                "interval": "hourly"
            }
            
            async with session.get(url, params=params_1h) as response:
                if response.status == 200:
                    data = await response.json()
                    prices = data.get("prices", [])
                    if len(prices) >= 2:
                        # 1h ago price
                        price_1h_ago = prices[-2][1] if len(prices) >= 2 else prices[0][1]
                        if price_1h_ago > 0:
                            changes["1h"] = ((current_price - price_1h_ago) / price_1h_ago) * 100
                        else:
                            changes["1h"] = 0
                        
                        # Approximate 5m and 1m (using interpolation)
                        # For simplicity, we'll use 1h change scaled down
                        changes["5m"] = changes["1h"] / 12  # Approximate
                        changes["1m"] = changes["1h"] / 60  # Approximate
                    else:
                        changes["1h"] = changes["24h"] / 24
                        changes["5m"] = changes["1h"] / 12
                        changes["1m"] = changes["1h"] / 60
            
            return changes
        
        except Exception as e:
            logger.error(f"Error fetching price changes for {symbol}: {e}")
            return None
    
    async def get_ohlc(
        self,
        symbol: str,
        days: int = 1,
        vs_currency: str = "usd"
    ) -> Optional[List[List[float]]]:
        """
        Get OHLC (Open, High, Low, Close) data.
        
        Args:
            symbol: Cryptocurrency symbol
            days: Number of days (1, 7, 30)
            vs_currency: Currency to compare against
        
        Returns:
            List of [timestamp, open, high, low, close] lists
        """
        try:
            session = await self._get_session()
            url = f"{self.base_url}/coins/{symbol.lower()}/ohlc"
            
            params = {
                "vs_currency": vs_currency,
                "days": str(days)
            }
            
            async with session.get(url, params=params) as response:
                if response.status == 200:
                    data = await response.json()
                    return data
                else:
                    logger.error(f"CoinGecko OHLC API error: {response.status}")
                    return None
        
        except Exception as e:
            logger.error(f"Error fetching OHLC for {symbol}: {e}")
            return None
    
    async def search_symbol(self, query: str) -> Optional[str]:
        """
        Search for cryptocurrency symbol by name or symbol.
        
        Args:
            query: Search query
        
        Returns:
            CoinGecko ID or None if not found
        """
        try:
            session = await self._get_session()
            url = f"{self.base_url}/search"
            
            params = {"query": query.lower()}
            
            async with session.get(url, params=params) as response:
                if response.status == 200:
                    data = await response.json()
                    coins = data.get("coins", [])
                    if coins:
                        # Return the first match's ID
                        return coins[0].get("id")
                return None
        
        except Exception as e:
            logger.error(f"Error searching symbol {query}: {e}")
            return None

