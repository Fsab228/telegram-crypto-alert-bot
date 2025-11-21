"""
Price command handler.
"""

from aiogram import Router, F
from aiogram.types import Message
from aiogram.filters import Command
from loguru import logger
from bot.services.coingecko import CoinGeckoService
from bot.utils.validators import validate_symbol
from bot.utils.formatters import format_price_message

router = Router()
coingecko = CoinGeckoService()


@router.message(Command("price"))
async def cmd_price(message: Message):
    """Handle /price command."""
    try:
        # Parse command arguments
        parts = message.text.split(maxsplit=1)
        if len(parts) < 2:
            await message.answer(
                "❌ Please specify a cryptocurrency symbol.\n\n"
                "Example: /price btc"
            )
            return
        
        symbol = parts[1].strip().lower()
        
        # Validate symbol
        if not validate_symbol(symbol):
            await message.answer(
                f"❌ Invalid symbol: {symbol}\n"
                "Please use a valid cryptocurrency symbol (e.g., btc, eth)"
            )
            return
        
        # Show loading message
        loading_msg = await message.answer("⏳ Fetching price data...")
        
        # Get price data
        price_data = await coingecko.get_price(symbol)
        if not price_data:
            await loading_msg.edit_text(
                f"❌ Could not fetch price for {symbol.upper()}.\n"
                "Please check the symbol and try again."
            )
            return
        
        # Get price changes
        changes = await coingecko.get_price_changes(symbol)
        if not changes:
            # Fallback to 24h change only
            changes = {
                "1m": 0,
                "5m": 0,
                "1h": 0,
                "24h": price_data.get("change_24h", 0)
            }
        
        # Format and send message
        formatted_message = format_price_message(
            symbol=symbol,
            price=price_data["price"],
            price_changes=changes,
            market_cap=price_data.get("market_cap"),
            volume_24h=price_data.get("volume_24h")
        )
        
        await loading_msg.edit_text(formatted_message, parse_mode="HTML")
    
    except Exception as e:
        logger.error(f"Error in price command: {e}")
        await message.answer(
            "❌ An error occurred while fetching the price.\n"
            "Please try again later."
        )


@router.message(F.text == "💰 Price")
async def price_button(message: Message):
    """Handle price button."""
    await message.answer(
        "💰 <b>Get Price</b>\n\n"
        "Send: /price &lt;symbol&gt;\n\n"
        "Examples:\n"
        "• /price btc\n"
        "• /price eth\n"
        "• /price sol",
        parse_mode="HTML"
    )

