"""
Message formatting utilities.
"""

from datetime import datetime
from typing import Optional
import pytz


def format_price_message(
    symbol: str,
    price: float,
    price_changes: dict,
    market_cap: Optional[float] = None,
    volume_24h: Optional[float] = None
) -> str:
    """
    Format price information message.
    
    Args:
        symbol: Cryptocurrency symbol (e.g., 'BTC', 'ETH')
        price: Current price
        price_changes: Dict with keys '1m', '5m', '1h', '24h' and percentage values
        market_cap: Optional market cap
        volume_24h: Optional 24h volume
    
    Returns:
        Formatted message string
    """
    symbol_upper = symbol.upper()
    
    # Emoji based on 24h change
    emoji_24h = "🟢" if price_changes.get("24h", 0) >= 0 else "🔴"
    
    message = f"{emoji_24h} <b>{symbol_upper}</b>\n\n"
    message += f"💰 <b>Price:</b> ${price:,.2f}\n\n"
    
    # Price changes
    message += "<b>Price Changes:</b>\n"
    for period, change in price_changes.items():
        change_emoji = "📈" if change >= 0 else "📉"
        change_sign = "+" if change >= 0 else ""
        message += f"  {change_emoji} {period.upper()}: {change_sign}{change:.2f}%\n"
    
    # Additional info
    if market_cap:
        message += f"\n💎 <b>Market Cap:</b> ${market_cap:,.0f}"
    if volume_24h:
        message += f"\n📊 <b>24h Volume:</b> ${volume_24h:,.0f}"
    
    return message


def format_alert_notification(
    symbol: str,
    price: float,
    change_24h: float,
    condition: str,
    alert_id: str
) -> str:
    """
    Format alert notification message.
    
    Args:
        symbol: Cryptocurrency symbol
        price: Current price
        change_24h: 24h price change percentage
        condition: Alert condition
        alert_id: Alert ID
    
    Returns:
        Formatted notification message
    """
    symbol_upper = symbol.upper()
    emoji = "🟢" if change_24h >= 0 else "🔴"
    change_sign = "+" if change_24h >= 0 else ""
    
    # Get current time in configured timezone
    tz = pytz.timezone("Europe/Chisinau")
    utc_now = datetime.utcnow().replace(tzinfo=pytz.UTC)
    local_time = utc_now.astimezone(tz)
    
    message = f"🔔 <b>Alert Triggered!</b>\n\n"
    message += f"{emoji} <b>{symbol_upper}</b>\n"
    message += f"💰 <b>Price:</b> ${price:,.2f}\n"
    message += f"📊 <b>24h Change:</b> {change_sign}{change_24h:.2f}%\n"
    message += f"⚙️ <b>Condition:</b> {condition}\n"
    message += f"🆔 <b>Alert ID:</b> <code>{alert_id}</code>\n"
    message += f"🕐 <b>Time (UTC):</b> {utc_now.strftime('%Y-%m-%d %H:%M:%S')} UTC\n"
    message += f"🕐 <b>Time (Local):</b> {local_time.strftime('%Y-%m-%d %H:%M:%S')} {tz.zone}"
    
    return message


def format_alerts_list(alerts: list) -> str:
    """
    Format list of active alerts.
    
    Args:
        alerts: List of alert dictionaries
    
    Returns:
        Formatted message string
    """
    if not alerts:
        return "📋 <b>No active alerts</b>\n\nUse /watch to create a new alert."
    
    message = f"📋 <b>Active Alerts ({len(alerts)})</b>\n\n"
    
    for alert in alerts:
        alert_id = alert.get("alert_id", "N/A")
        symbol = alert.get("symbol", "N/A").upper()
        condition = alert.get("condition", "N/A")
        created_at = alert.get("created_at", "N/A")
        
        message += f"🆔 <b>ID:</b> <code>{alert_id}</code>\n"
        message += f"💰 <b>Symbol:</b> {symbol}\n"
        message += f"⚙️ <b>Condition:</b> {condition}\n"
        message += f"📅 <b>Created:</b> {created_at}\n"
        message += "─" * 20 + "\n\n"
    
    return message


def format_history_message(
    symbol: str,
    period: str,
    data: list
) -> str:
    """
    Format price history message.
    
    Args:
        symbol: Cryptocurrency symbol
        period: Period (1d, 7d, 30d)
        data: List of OHLC data points
    
    Returns:
        Formatted message string
    """
    symbol_upper = symbol.upper()
    
    if not data:
        return f"❌ No data available for {symbol_upper} ({period})"
    
    # Calculate stats
    prices = [point[1] for point in data]  # High prices
    if prices:
        high = max(prices)
        low = min(prices)
        open_price = data[0][1] if data else 0
        close_price = data[-1][4] if data else 0
        change = ((close_price - open_price) / open_price * 100) if open_price > 0 else 0
        
        message = f"📊 <b>{symbol_upper} History ({period.upper()})</b>\n\n"
        message += f"📈 <b>High:</b> ${high:,.2f}\n"
        message += f"📉 <b>Low:</b> ${low:,.2f}\n"
        message += f"🔵 <b>Open:</b> ${open_price:,.2f}\n"
        message += f"🟢 <b>Close:</b> ${close_price:,.2f}\n"
        change_sign = "+" if change >= 0 else ""
        message += f"📊 <b>Change:</b> {change_sign}{change:.2f}%\n"
        message += f"📅 <b>Data Points:</b> {len(data)}"
        
        return message
    
    return f"❌ No valid data for {symbol_upper} ({period})"

