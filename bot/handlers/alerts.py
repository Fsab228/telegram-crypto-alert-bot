"""
Alert management handlers.
"""

from aiogram import Router, F
from aiogram.types import Message, CallbackQuery
from aiogram.filters import Command
from loguru import logger
from bot.services.alerts import AlertService
from bot.services.coingecko import CoinGeckoService
from bot.utils.validators import validate_symbol, validate_alert_condition, parse_alert_condition
from bot.utils.formatters import format_alerts_list, format_price_message
from bot.keyboards.menu import get_alert_actions_keyboard

router = Router()
alerts_service = AlertService()
coingecko = CoinGeckoService()


async def _ensure_alerts_connected():
    """Ensure alerts service is connected."""
    try:
        if alerts_service.redis is None:
            await alerts_service.connect()
        else:
            await alerts_service.redis.ping()
    except Exception:
        await alerts_service.connect()


@router.message(Command("watch"))
async def cmd_watch(message: Message):
    """Handle /watch command."""
    try:
        await _ensure_alerts_connected()
        # Parse command: /watch symbol condition
        parts = message.text.split(maxsplit=2)
        if len(parts) < 3:
            await message.answer(
                "❌ Invalid format. Usage:\n\n"
                "<b>/watch &lt;symbol&gt; &lt;condition&gt;</b>\n\n"
                "<b>Examples:</b>\n"
                "• /watch btc pct>-3%:15m\n"
                "• /watch eth price<3000\n"
                "• /watch btc pct<2%:1h\n\n"
                "<b>Conditions:</b>\n"
                "• pct&gt;-3%:15m - percentage change\n"
                "• price&lt;60000 - price threshold",
                parse_mode="HTML"
            )
            return
        
        symbol = parts[1].strip().lower()
        condition = parts[2].strip()
        
        # Validate symbol
        if not validate_symbol(symbol):
            await message.answer(
                f"❌ Invalid symbol: {symbol}\n"
                "Please use a valid cryptocurrency symbol."
            )
            return
        
        # Validate condition
        is_valid, error_msg = validate_alert_condition(condition)
        if not is_valid:
            await message.answer(f"❌ {error_msg}")
            return
        
        # Check if symbol exists (optional, can skip for speed)
        # price_data = await coingecko.get_price(symbol)
        # if not price_data:
        #     await message.answer(
        #         f"❌ Could not find cryptocurrency: {symbol.upper()}\n"
        #         "Please check the symbol and try again."
        #     )
        #     return
        
        # Create alert
        alert_id = await alerts_service.create_alert(
            user_id=message.from_user.id,
            symbol=symbol,
            condition=condition
        )
        
        if alert_id:
            parsed = parse_alert_condition(condition)
            condition_desc = condition
            if parsed:
                cond_type, operator, value, time_period = parsed
                if cond_type == "price":
                    condition_desc = f"price {operator} ${value:,.2f}"
                elif cond_type == "pct":
                    time_str = f" in {time_period}" if time_period else ""
                    condition_desc = f"change {operator} {value}%{time_str}"
            
            await message.answer(
                f"✅ <b>Alert created!</b>\n\n"
                f"💰 <b>Symbol:</b> {symbol.upper()}\n"
                f"⚙️ <b>Condition:</b> {condition_desc}\n"
                f"🆔 <b>Alert ID:</b> <code>{alert_id}</code>\n\n"
                f"You will receive a notification when the condition is met.\n"
                f"Use /alerts to view all your alerts.",
                parse_mode="HTML"
            )
        else:
            await message.answer(
                "❌ Failed to create alert.\n"
                "Please try again later."
            )
    
    except Exception as e:
        logger.error(f"Error in watch command: {e}")
        await message.answer(
            "❌ An error occurred while creating the alert.\n"
            "Please try again later."
        )


@router.message(Command("unwatch"))
async def cmd_unwatch(message: Message):
    """Handle /unwatch command."""
    try:
        await _ensure_alerts_connected()
        parts = message.text.split(maxsplit=1)
        if len(parts) < 2:
            await message.answer(
                "❌ Please specify alert ID or symbol.\n\n"
                "Usage:\n"
                "• /unwatch &lt;alert_id&gt;\n"
                "• /unwatch &lt;symbol&gt; (deletes all alerts for symbol)"
            )
            return
        
        identifier = parts[1].strip()
        user_id = message.from_user.id
        
        # Try to delete by alert ID first
        deleted = await alerts_service.delete_alert(identifier, user_id)
        
        if deleted:
            await message.answer(
                f"✅ Alert <code>{identifier}</code> deleted successfully.",
                parse_mode="HTML"
            )
        else:
            # Try to delete by symbol
            if validate_symbol(identifier):
                count = await alerts_service.delete_alerts_by_symbol(user_id, identifier)
                if count > 0:
                    await message.answer(
                        f"✅ Deleted {count} alert(s) for {identifier.upper()}."
                    )
                else:
                    await message.answer(
                        f"❌ No alerts found for {identifier.upper()}.\n"
                        "Use /alerts to view your alerts."
                    )
            else:
                await message.answer(
                    f"❌ Alert <code>{identifier}</code> not found.\n"
                    "Use /alerts to view your alerts.",
                    parse_mode="HTML"
                )
    
    except Exception as e:
        logger.error(f"Error in unwatch command: {e}")
        await message.answer(
            "❌ An error occurred while deleting the alert.\n"
            "Please try again later."
        )


@router.message(Command("alerts"))
async def cmd_alerts(message: Message):
    """Handle /alerts command."""
    try:
        await _ensure_alerts_connected()
        user_id = message.from_user.id
        alerts = await alerts_service.get_user_alerts(user_id)
        
        message_text = format_alerts_list(alerts)
        await message.answer(message_text, parse_mode="HTML")
    
    except Exception as e:
        logger.error(f"Error in alerts command: {e}")
        await message.answer(
            "❌ An error occurred while fetching alerts.\n"
            "Please try again later."
        )


@router.message(F.text == "📊 Alerts")
async def alerts_button(message: Message):
    """Handle alerts button."""
    await cmd_alerts(message)


@router.callback_query(F.data.startswith("delete_alert:"))
async def callback_delete_alert(callback: CallbackQuery):
    """Handle delete alert callback."""
    try:
        alert_id = callback.data.split(":", 1)[1]
        user_id = callback.from_user.id
        
        deleted = await alerts_service.delete_alert(alert_id, user_id)
        
        if deleted:
            await callback.answer("✅ Alert deleted", show_alert=True)
            await callback.message.edit_text(
                "✅ <b>Alert deleted</b>\n\n"
                f"Alert <code>{alert_id}</code> has been removed.",
                parse_mode="HTML"
            )
        else:
            await callback.answer("❌ Alert not found", show_alert=True)
    
    except Exception as e:
        logger.error(f"Error deleting alert via callback: {e}")
        await callback.answer("❌ Error deleting alert", show_alert=True)


@router.callback_query(F.data.startswith("show_price:"))
async def callback_show_price(callback: CallbackQuery):
    """Handle show price callback."""
    try:
        symbol = callback.data.split(":", 1)[1]
        
        # Get price data
        price_data = await coingecko.get_price(symbol)
        if not price_data:
            await callback.answer("❌ Could not fetch price", show_alert=True)
            return
        
        changes = await coingecko.get_price_changes(symbol)
        if not changes:
            changes = {
                "1m": 0,
                "5m": 0,
                "1h": 0,
                "24h": price_data.get("change_24h", 0)
            }
        
        formatted_message = format_price_message(
            symbol=symbol,
            price=price_data["price"],
            price_changes=changes,
            market_cap=price_data.get("market_cap"),
            volume_24h=price_data.get("volume_24h")
        )
        
        await callback.message.edit_text(formatted_message, parse_mode="HTML")
        await callback.answer()
    
    except Exception as e:
        logger.error(f"Error showing price via callback: {e}")
        await callback.answer("❌ Error fetching price", show_alert=True)


@router.callback_query(F.data == "create_alert")
async def callback_create_alert(callback: CallbackQuery):
    """Handle create alert callback."""
    await callback.answer()
    await callback.message.answer(
        "📝 <b>Create Alert</b>\n\n"
        "Use /watch command:\n\n"
        "<b>Examples:</b>\n"
        "• /watch btc pct>-3%:15m\n"
        "• /watch eth price<3000",
        parse_mode="HTML"
    )

