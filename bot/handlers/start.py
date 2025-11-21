"""
Start command handler.
"""

from aiogram import Router, F
from aiogram.types import Message
from aiogram.filters import Command
from bot.keyboards.menu import get_main_menu

router = Router()


@router.message(Command("start"))
async def cmd_start(message: Message):
    """Handle /start command."""
    welcome_text = (
        "👋 <b>Welcome to Crypto Alert Bot!</b>\n\n"
        "I help you monitor cryptocurrency prices and set up price alerts.\n\n"
        "<b>Available commands:</b>\n"
        "• /price &lt;symbol&gt; - Get current price\n"
        "• /watch &lt;symbol&gt; &lt;condition&gt; - Create alert\n"
        "• /unwatch &lt;alert_id&gt; - Delete alert\n"
        "• /alerts - List your active alerts\n"
        "• /history &lt;symbol&gt; &lt;period&gt; - Price history\n\n"
        "<b>Alert examples:</b>\n"
        "• /watch btc pct>-3%:15m\n"
        "• /watch eth price<3000\n"
        "• /watch btc pct<2%:1h\n\n"
        "Use the menu buttons below or type commands directly!"
    )
    
    await message.answer(
        welcome_text,
        reply_markup=get_main_menu(),
        parse_mode="HTML"
    )


@router.message(F.text == "ℹ️ Help")
async def cmd_help(message: Message):
    """Handle help button."""
    help_text = (
        "<b>📖 Help Guide</b>\n\n"
        "<b>Price Commands:</b>\n"
        "• /price btc - Get Bitcoin price\n"
        "• /price eth - Get Ethereum price\n\n"
        "<b>Alert Commands:</b>\n"
        "• /watch btc pct>-3%:15m - Alert if BTC drops more than 3% in 15m\n"
        "• /watch eth price<3000 - Alert if ETH price below 3000\n"
        "• /watch btc pct<2%:1h - Alert if BTC rises more than 2% in 1h\n"
        "• /alerts - View all your alerts\n"
        "• /unwatch &lt;alert_id&gt; - Delete an alert\n\n"
        "<b>History Commands:</b>\n"
        "• /history btc 1d - 1 day history\n"
        "• /history eth 7d - 7 days history\n"
        "• /history btc 30d - 30 days history\n\n"
        "<b>Supported periods:</b> 1d, 7d, 30d"
    )
    
    await message.answer(help_text, parse_mode="HTML")

