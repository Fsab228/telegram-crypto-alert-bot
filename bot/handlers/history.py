"""
History command handler.
"""

from aiogram import Router, F
from aiogram.types import Message
from aiogram.filters import Command
from loguru import logger
from bot.services.coingecko import CoinGeckoService
from bot.utils.validators import validate_symbol, validate_period
from bot.utils.formatters import format_history_message

router = Router()
coingecko = CoinGeckoService()


@router.message(Command("history"))
async def cmd_history(message: Message):
    """Handle /history command."""
    try:
        # Parse command: /history symbol period
        parts = message.text.split(maxsplit=2)
        if len(parts) < 3:
            await message.answer(
                "❌ Invalid format. Usage:\n\n"
                "<b>/history &lt;symbol&gt; &lt;period&gt;</b>\n\n"
                "<b>Examples:</b>\n"
                "• /history btc 1d\n"
                "• /history eth 7d\n"
                "• /history btc 30d\n\n"
                "<b>Supported periods:</b> 1d, 7d, 30d",
                parse_mode="HTML"
            )
            return
        
        symbol = parts[1].strip().lower()
        period = parts[2].strip().lower()
        
        # Validate symbol
        if not validate_symbol(symbol):
            await message.answer(
                f"❌ Invalid symbol: {symbol}\n"
                "Please use a valid cryptocurrency symbol."
            )
            return
        
        # Validate period
        if not validate_period(period):
            await message.answer(
                f"❌ Invalid period: {period}\n"
                "Supported periods: 1d, 7d, 30d"
            )
            return
        
        # Map period to days
        days_map = {"1d": 1, "7d": 7, "30d": 30}
        days = days_map[period]
        
        # Show loading message
        loading_msg = await message.answer("⏳ Fetching history data...")
        
        # Get OHLC data
        ohlc_data = await coingecko.get_ohlc(symbol, days=days)
        
        if not ohlc_data:
            await loading_msg.edit_text(
                f"❌ Could not fetch history for {symbol.upper()}.\n"
                "Please check the symbol and try again."
            )
            return
        
        # Format and send message
        formatted_message = format_history_message(
            symbol=symbol,
            period=period,
            data=ohlc_data
        )
        
        await loading_msg.edit_text(formatted_message, parse_mode="HTML")
    
    except Exception as e:
        logger.error(f"Error in history command: {e}")
        await message.answer(
            "❌ An error occurred while fetching history.\n"
            "Please try again later."
        )


@router.message(F.text == "📈 History")
async def history_button(message: Message):
    """Handle history button."""
    await message.answer(
        "📈 <b>Price History</b>\n\n"
        "Send: /history &lt;symbol&gt; &lt;period&gt;\n\n"
        "<b>Examples:</b>\n"
        "• /history btc 1d\n"
        "• /history eth 7d\n"
        "• /history sol 30d\n\n"
        "<b>Supported periods:</b> 1d, 7d, 30d",
        parse_mode="HTML"
    )

