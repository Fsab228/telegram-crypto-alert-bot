"""
Background price watcher service.
"""

import asyncio
from typing import Dict, Optional
from loguru import logger
from bot.config import Config
from bot.services.coingecko import CoinGeckoService
from bot.services.alerts import AlertService
from bot.services.binance import BinanceService
from bot.utils.validators import parse_alert_condition
from bot.utils.formatters import format_alert_notification
from aiogram import Bot


class PriceWatcher:
    """Background service that monitors prices and triggers alerts."""
    
    def __init__(self, bot: Bot):
        self.bot = bot
        self.coingecko = CoinGeckoService()
        self.binance = BinanceService()
        self.alerts = AlertService()
        self.running = False
        self.task: Optional[asyncio.Task] = None
    
    async def start(self):
        """Start the watcher."""
        try:
            await self.alerts.connect()
            self.running = True
            self.task = asyncio.create_task(self._watch_loop())
            logger.info("Price watcher started")
        except Exception as e:
            logger.error(f"Failed to start price watcher: {e}")
            raise
    
    async def stop(self):
        """Stop the watcher."""
        self.running = False
        if self.task:
            self.task.cancel()
            try:
                await self.task
            except asyncio.CancelledError:
                pass
        
        await self.coingecko.close()
        await self.binance.close()
        await self.alerts.close()
        logger.info("Price watcher stopped")
    
    async def _watch_loop(self):
        """Main watch loop."""
        while self.running:
            try:
                await self._check_alerts()
                await asyncio.sleep(Config.ALERT_CHECK_INTERVAL)
            except asyncio.CancelledError:
                break
            except Exception as e:
                logger.error(f"Error in watch loop: {e}")
                await asyncio.sleep(Config.ALERT_CHECK_INTERVAL)
    
    async def _check_alerts(self):
        """Check all active alerts."""
        try:
            alerts = await self.alerts.get_all_active_alerts()
            
            if not alerts:
                return
            
            # Group alerts by symbol for batch processing
            symbols = set(alert["symbol"] for alert in alerts)
            
            # Fetch prices for all symbols
            prices_data = {}
            for symbol in symbols:
                price_data = await self.coingecko.get_price(symbol)
                if price_data:
                    prices_data[symbol] = price_data
            
            # Check each alert
            for alert in alerts:
                symbol = alert["symbol"]
                if symbol not in prices_data:
                    continue
                
                price_data = prices_data[symbol]
                current_price = price_data["price"]
                change_24h = price_data.get("change_24h", 0)
                
                # Check rate limit
                if not await self.alerts.check_rate_limit(alert["alert_id"]):
                    continue
                
                # Check if condition is met
                if await self._check_condition(alert, current_price, price_data):
                    await self._trigger_alert(alert, current_price, change_24h)
        
        except Exception as e:
            logger.error(f"Error checking alerts: {e}")
    
    async def _check_condition(
        self,
        alert: Dict,
        current_price: float,
        price_data: Dict
    ) -> bool:
        """
        Check if alert condition is met.
        
        Args:
            alert: Alert dictionary
            current_price: Current price
            price_data: Price data from API
        
        Returns:
            True if condition is met, False otherwise
        """
        try:
            condition_type = alert.get("condition_type")
            operator = alert.get("condition_operator")
            value = alert.get("condition_value")
            time_period = alert.get("condition_time")
            
            if condition_type == "price":
                # Price condition: price<60000 or price>65000
                if operator == ">":
                    return current_price > value
                elif operator == "<":
                    return current_price < value
            
            elif condition_type == "pct":
                # Percentage condition: pct>-3%:15m
                # For simplicity, we'll use 24h change for now
                # In production, you'd want to track historical prices
                change = price_data.get("change_24h", 0)
                
                if operator == ">":
                    return change > value
                elif operator == "<":
                    return change < value
            
            return False
        
        except Exception as e:
            logger.error(f"Error checking condition for alert {alert.get('alert_id')}: {e}")
            return False
    
    async def _trigger_alert(
        self,
        alert: Dict,
        current_price: float,
        change_24h: float
    ):
        """Trigger an alert and send notification."""
        try:
            alert_id = alert["alert_id"]
            user_id = alert["user_id"]
            symbol = alert["symbol"]
            condition = alert["condition"]
            
            # Format notification message
            message = format_alert_notification(
                symbol=symbol,
                price=current_price,
                change_24h=change_24h,
                condition=condition,
                alert_id=alert_id
            )
            
            # Create inline keyboard
            from aiogram.types import InlineKeyboardMarkup, InlineKeyboardButton
            
            keyboard = InlineKeyboardMarkup(inline_keyboard=[
                [
                    InlineKeyboardButton(
                        text="❌ Delete Alert",
                        callback_data=f"delete_alert:{alert_id}"
                    ),
                    InlineKeyboardButton(
                        text="💰 Show Price",
                        callback_data=f"show_price:{symbol}"
                    )
                ],
                [
                    InlineKeyboardButton(
                        text="➕ Create New",
                        callback_data="create_alert"
                    )
                ]
            ])
            
            # Send notification
            await self.bot.send_message(
                chat_id=user_id,
                text=message,
                reply_markup=keyboard,
                parse_mode="HTML"
            )
            
            # Update rate limit and last triggered
            await self.alerts.set_rate_limit(alert_id)
            await self.alerts.update_alert_triggered(alert_id)
            
            logger.info(f"Triggered alert {alert_id} for user {user_id}: {symbol}")
        
        except Exception as e:
            logger.error(f"Error triggering alert {alert.get('alert_id')}: {e}")

