"""
Menu keyboards for the bot.
"""

from aiogram.types import ReplyKeyboardMarkup, KeyboardButton, InlineKeyboardMarkup, InlineKeyboardButton


def get_main_menu() -> ReplyKeyboardMarkup:
    """Get main menu keyboard."""
    keyboard = ReplyKeyboardMarkup(
        keyboard=[
            [
                KeyboardButton(text="💰 Price"),
                KeyboardButton(text="📊 Alerts")
            ],
            [
                KeyboardButton(text="📈 History"),
                KeyboardButton(text="ℹ️ Help")
            ]
        ],
        resize_keyboard=True
    )
    return keyboard


def get_alert_actions_keyboard(alert_id: str) -> InlineKeyboardMarkup:
    """Get keyboard for alert actions."""
    keyboard = InlineKeyboardMarkup(inline_keyboard=[
        [
            InlineKeyboardButton(
                text="❌ Delete",
                callback_data=f"delete_alert:{alert_id}"
            ),
            InlineKeyboardButton(
                text="💰 Show Price",
                callback_data=f"show_price_from_alert:{alert_id}"
            )
        ]
    ])
    return keyboard

