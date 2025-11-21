"""
Alert management service using Redis.
"""

import json
import uuid
from datetime import datetime, timedelta
from typing import Optional, List, Dict
try:
    import redis.asyncio as aioredis
except ImportError:
    import aioredis
from loguru import logger
from bot.config import Config
from bot.utils.validators import parse_alert_condition


class AlertService:
    """Service for managing alerts in Redis."""
    
    def __init__(self):
        self.redis: Optional[aioredis.Redis] = None
    
    async def connect(self):
        """Connect to Redis."""
        try:
            self.redis = await aioredis.from_url(
                Config.get_redis_url(),
                encoding="utf-8",
                decode_responses=True
            )
            await self.redis.ping()
            logger.info("Connected to Redis")
        except Exception as e:
            logger.error(f"Failed to connect to Redis: {e}")
            raise
    
    async def close(self):
        """Close Redis connection."""
        if self.redis:
            await self.redis.close()
    
    def _get_alert_key(self, alert_id: str) -> str:
        """Get Redis key for alert."""
        return f"alert:{alert_id}"
    
    def _get_user_alerts_key(self, user_id: int) -> str:
        """Get Redis key for user's alert list."""
        return f"user:{user_id}:alerts"
    
    def _get_rate_limit_key(self, alert_id: str) -> str:
        """Get Redis key for rate limiting."""
        return f"alert:{alert_id}:rate_limit"
    
    async def create_alert(
        self,
        user_id: int,
        symbol: str,
        condition: str
    ) -> Optional[str]:
        """
        Create a new alert.
        
        Args:
            user_id: Telegram user ID
            symbol: Cryptocurrency symbol
            condition: Alert condition string
        
        Returns:
            Alert ID or None if error
        """
        try:
            alert_id = str(uuid.uuid4())[:8]
            
            parsed = parse_alert_condition(condition)
            if not parsed:
                return None
            
            alert_data = {
                "alert_id": alert_id,
                "user_id": user_id,
                "symbol": symbol.lower(),
                "condition": condition,
                "condition_type": parsed[0],
                "condition_operator": parsed[1],
                "condition_value": parsed[2],
                "condition_time": parsed[3],
                "created_at": datetime.utcnow().isoformat(),
                "active": True,
                "last_triggered": None
            }
            
            # Store alert
            alert_key = self._get_alert_key(alert_id)
            await self.redis.setex(
                alert_key,
                86400 * 30,  # 30 days TTL
                json.dumps(alert_data)
            )
            
            # Add to user's alert list
            user_alerts_key = self._get_user_alerts_key(user_id)
            await self.redis.sadd(user_alerts_key, alert_id)
            await self.redis.expire(user_alerts_key, 86400 * 30)
            
            logger.info(f"Created alert {alert_id} for user {user_id}: {symbol} {condition}")
            return alert_id
        
        except Exception as e:
            logger.error(f"Error creating alert: {e}")
            return None
    
    async def get_alert(self, alert_id: str) -> Optional[Dict]:
        """Get alert by ID."""
        try:
            alert_key = self._get_alert_key(alert_id)
            data = await self.redis.get(alert_key)
            if data:
                return json.loads(data)
            return None
        except Exception as e:
            logger.error(f"Error getting alert {alert_id}: {e}")
            return None
    
    async def get_user_alerts(self, user_id: int) -> List[Dict]:
        """Get all alerts for a user."""
        try:
            user_alerts_key = self._get_user_alerts_key(user_id)
            alert_ids = await self.redis.smembers(user_alerts_key)
            
            alerts = []
            for alert_id in alert_ids:
                alert = await self.get_alert(alert_id)
                if alert and alert.get("active"):
                    alerts.append(alert)
            
            # Sort by creation time (newest first)
            alerts.sort(key=lambda x: x.get("created_at", ""), reverse=True)
            return alerts
        
        except Exception as e:
            logger.error(f"Error getting user alerts for {user_id}: {e}")
            return []
    
    async def delete_alert(self, alert_id: str, user_id: int) -> bool:
        """Delete an alert."""
        try:
            alert = await self.get_alert(alert_id)
            if not alert:
                return False
            
            # Check ownership
            if alert.get("user_id") != user_id:
                return False
            
            # Delete alert
            alert_key = self._get_alert_key(alert_id)
            await self.redis.delete(alert_key)
            
            # Remove from user's list
            user_alerts_key = self._get_user_alerts_key(user_id)
            await self.redis.srem(user_alerts_key, alert_id)
            
            # Delete rate limit key
            rate_limit_key = self._get_rate_limit_key(alert_id)
            await self.redis.delete(rate_limit_key)
            
            logger.info(f"Deleted alert {alert_id} for user {user_id}")
            return True
        
        except Exception as e:
            logger.error(f"Error deleting alert {alert_id}: {e}")
            return False
    
    async def delete_alerts_by_symbol(self, user_id: int, symbol: str) -> int:
        """Delete all alerts for a symbol."""
        try:
            alerts = await self.get_user_alerts(user_id)
            deleted_count = 0
            
            for alert in alerts:
                if alert.get("symbol", "").lower() == symbol.lower():
                    if await self.delete_alert(alert["alert_id"], user_id):
                        deleted_count += 1
            
            return deleted_count
        
        except Exception as e:
            logger.error(f"Error deleting alerts for symbol {symbol}: {e}")
            return 0
    
    async def get_all_active_alerts(self) -> List[Dict]:
        """Get all active alerts (for watcher)."""
        try:
            # Get all alert keys
            pattern = "alert:*"
            keys = []
            async for key in self.redis.scan_iter(match=pattern):
                keys.append(key)
            
            alerts = []
            for key in keys:
                data = await self.redis.get(key)
                if data:
                    alert = json.loads(data)
                    if alert.get("active"):
                        alerts.append(alert)
            
            return alerts
        
        except Exception as e:
            logger.error(f"Error getting all active alerts: {e}")
            return []
    
    async def check_rate_limit(self, alert_id: str) -> bool:
        """
        Check if alert can be triggered (rate limiting).
        
        Returns:
            True if can trigger, False if rate limited
        """
        try:
            rate_limit_key = self._get_rate_limit_key(alert_id)
            last_triggered = await self.redis.get(rate_limit_key)
            
            if not last_triggered:
                return True
            
            last_time = datetime.fromisoformat(last_triggered)
            time_diff = datetime.utcnow() - last_time
            
            # Check if enough time has passed
            limit_minutes = Config.RATE_LIMIT_MINUTES
            return time_diff >= timedelta(minutes=limit_minutes)
        
        except Exception as e:
            logger.error(f"Error checking rate limit for {alert_id}: {e}")
            return True
    
    async def set_rate_limit(self, alert_id: str):
        """Set rate limit timestamp for alert."""
        try:
            rate_limit_key = self._get_rate_limit_key(alert_id)
            await self.redis.setex(
                rate_limit_key,
                3600,  # 1 hour TTL
                datetime.utcnow().isoformat()
            )
        except Exception as e:
            logger.error(f"Error setting rate limit for {alert_id}: {e}")
    
    async def update_alert_triggered(self, alert_id: str):
        """Update alert's last triggered timestamp."""
        try:
            alert = await self.get_alert(alert_id)
            if alert:
                alert["last_triggered"] = datetime.utcnow().isoformat()
                alert_key = self._get_alert_key(alert_id)
                await self.redis.setex(
                    alert_key,
                    86400 * 30,
                    json.dumps(alert)
                )
        except Exception as e:
            logger.error(f"Error updating alert triggered time for {alert_id}: {e}")

