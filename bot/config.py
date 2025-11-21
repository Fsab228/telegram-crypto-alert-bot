"""
Configuration module for Crypto Alert Bot.
Loads environment variables and provides configuration settings.
"""

import os
from pathlib import Path
from typing import Optional
from dotenv import load_dotenv

# Load .env file
base_dir = Path(__file__).resolve().parent.parent
env_file = base_dir / ".env"

if env_file.exists():
    load_dotenv(dotenv_path=str(env_file), override=True)
else:
    load_dotenv()


class Config:
    """Bot configuration settings."""
    
    # Telegram
    TELEGRAM_TOKEN: str = os.getenv("TELEGRAM_TOKEN", "")
    
    # CoinGecko API
    COINGECKO_API_KEY: Optional[str] = os.getenv("COINGECKO_API_KEY") or None
    COINGECKO_BASE_URL: str = "https://api.coingecko.com/api/v3"
    
    # Binance API (optional)
    BINANCE_API_KEY: Optional[str] = os.getenv("BINANCE_API_KEY") or None
    BINANCE_API_SECRET: Optional[str] = os.getenv("BINANCE_API_SECRET") or None
    BINANCE_BASE_URL: str = "https://api.binance.com/api/v3"
    
    # Redis
    REDIS_HOST: str = os.getenv("REDIS_HOST", "localhost")
    REDIS_PORT: int = int(os.getenv("REDIS_PORT", "6379"))
    REDIS_DB: int = int(os.getenv("REDIS_DB", "0"))
    REDIS_PASSWORD: Optional[str] = os.getenv("REDIS_PASSWORD") or None
    
    # Bot settings
    ALERT_CHECK_INTERVAL: int = int(os.getenv("ALERT_CHECK_INTERVAL", "10"))  # seconds
    RATE_LIMIT_MINUTES: int = int(os.getenv("RATE_LIMIT_MINUTES", "3"))  # minutes
    TIMEZONE: str = os.getenv("TIMEZONE", "Europe/Chisinau")
    
    # Logging
    LOG_LEVEL: str = os.getenv("LOG_LEVEL", "INFO")
    
    @classmethod
    def validate(cls) -> bool:
        """Validate required configuration."""
        if not cls.TELEGRAM_TOKEN:
            raise ValueError("TELEGRAM_TOKEN is not set in environment variables")
        return True
    
    @classmethod
    def get_redis_url(cls) -> str:
        """Get Redis connection URL."""
        if cls.REDIS_PASSWORD:
            return f"redis://:{cls.REDIS_PASSWORD}@{cls.REDIS_HOST}:{cls.REDIS_PORT}/{cls.REDIS_DB}"
        return f"redis://{cls.REDIS_HOST}:{cls.REDIS_PORT}/{cls.REDIS_DB}"

