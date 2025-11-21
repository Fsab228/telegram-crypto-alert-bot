"""
Main bot entry point.
"""

import asyncio
import sys
from loguru import logger
from aiogram import Bot, Dispatcher
from aiogram.enums import ParseMode
from aiogram.client.default import DefaultBotProperties
from bot.config import Config
from bot.handlers import start, price, alerts, history
from bot.services.watcher import PriceWatcher
from bot.services.alerts import AlertService


async def main():
    """Main function to start the bot."""
    try:
        # Validate configuration
        Config.validate()
        logger.info("Configuration validated")
        
        # Initialize bot and dispatcher
        bot = Bot(
            token=Config.TELEGRAM_TOKEN,
            default=DefaultBotProperties(parse_mode=ParseMode.HTML)
        )
        dp = Dispatcher()
        
        # Initialize alerts service first
        alerts_service = AlertService()
        await alerts_service.connect()
        logger.info("Alerts service connected")
        
        # Register routers
        dp.include_router(start.router)
        dp.include_router(price.router)
        dp.include_router(alerts.router)
        dp.include_router(history.router)
        
        # Start price watcher
        watcher = PriceWatcher(bot)
        await watcher.start()
        logger.info("Price watcher started")
        
        # Get bot info
        bot_info = await bot.get_me()
        logger.info(f"Bot started: @{bot_info.username} ({bot_info.first_name})")
        
        # Start polling
        await dp.start_polling(bot, allowed_updates=dp.resolve_used_update_types())
    
    except KeyboardInterrupt:
        logger.info("Bot stopped by user")
    except Exception as e:
        logger.error(f"Fatal error: {e}", exc_info=True)
        sys.exit(1)
    finally:
        if 'watcher' in locals():
            await watcher.stop()
        if 'alerts_service' in locals():
            await alerts_service.close()
        if 'bot' in locals():
            await bot.session.close()
        logger.info("Bot shutdown complete")


if __name__ == "__main__":
    # Configure logging
    logger.remove()
    logger.add(
        sys.stdout,
        format="<green>{time:YYYY-MM-DD HH:mm:ss}</green> | <level>{level: <8}</level> | <cyan>{name}</cyan>:<cyan>{function}</cyan>:<cyan>{line}</cyan> - <level>{message}</level>",
        level=Config.LOG_LEVEL
    )
    logger.add(
        "logs/bot.log",
        rotation="10 MB",
        retention="7 days",
        format="{time:YYYY-MM-DD HH:mm:ss} | {level: <8} | {name}:{function}:{line} - {message}",
        level=Config.LOG_LEVEL
    )
    
    try:
        asyncio.run(main())
    except KeyboardInterrupt:
        logger.info("Bot stopped")

