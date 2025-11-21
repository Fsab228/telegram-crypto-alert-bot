# Usage Examples

This document provides practical examples of using the Crypto Alert Bot.

## Basic Commands

### Get Current Price

```
/price btc
```

**Response:**
```
🟢 BTC

💰 Price: $50,234.56

Price Changes:
  📈 1M: +0.5%
  📈 5M: +1.2%
  📉 1H: -2.5%
  📈 24H: +5.0%

💎 Market Cap: $987,654,321,000
📊 24h Volume: $12,345,678,900
```

### View Price History

```
/history btc 7d
```

**Response:**
```
📊 BTC History (7D)

📈 High: $52,000.00
📉 Low: $48,500.00
🔵 Open: $49,000.00
🟢 Close: $50,234.56
📊 Change: +2.52%
📅 Data Points: 168
```

## Alert Examples

### Price Threshold Alerts

**Alert when Bitcoin drops below $50,000:**
```
/watch btc price<50000
```

**Alert when Ethereum rises above $3,000:**
```
/watch eth price>3000
```

**Alert when Solana drops below $100:**
```
/watch sol price<100
```

### Percentage Change Alerts

**Alert if Bitcoin drops more than 3% in 15 minutes:**
```
/watch btc pct>-3%:15m
```

**Alert if Ethereum rises more than 2% in 1 hour:**
```
/watch eth pct<2%:1h
```

**Alert if Bitcoin drops more than 5% (defaults to 15m):**
```
/watch btc pct>-5%
```

### Complex Scenarios

**Scenario 1: Buy Opportunity**
You want to buy Bitcoin when it drops significantly:
```
/watch btc price<45000
/watch btc pct>-10%:1h
```

**Scenario 2: Sell Opportunity**
You want to sell when price rises:
```
/watch btc price>55000
/watch btc pct<5%:1h
```

**Scenario 3: Volatility Alert**
You want to know about sudden price movements:
```
/watch btc pct>-5%:15m
/watch btc pct<5%:15m
```

## Managing Alerts

### View All Alerts

```
/alerts
```

**Response:**
```
📋 Active Alerts (3)

🆔 ID: abc12345
💰 Symbol: BTC
⚙️ Condition: price < 50000
📅 Created: 2024-01-15T10:30:00
────────────────────

🆔 ID: def67890
💰 Symbol: ETH
⚙️ Condition: pct > -3%:15m
📅 Created: 2024-01-15T11:00:00
────────────────────

🆔 ID: ghi11111
💰 Symbol: SOL
⚙️ Condition: price > 100
📅 Created: 2024-01-15T12:00:00
────────────────────
```

### Delete Specific Alert

```
/unwatch abc12345
```

**Response:**
```
✅ Alert abc12345 deleted successfully.
```

### Delete All Alerts for a Symbol

```
/unwatch btc
```

**Response:**
```
✅ Deleted 2 alert(s) for BTC.
```

## Alert Notifications

When an alert condition is met, you'll receive a notification:

```
🔔 Alert Triggered!

🟢 BTC
💰 Price: $49,500.00
📊 24h Change: +4.5%
⚙️ Condition: price < 50000
🆔 Alert ID: abc12345
🕐 Time (UTC): 2024-01-15 14:30:00 UTC
🕐 Time (Local): 2024-01-15 16:30:00 Europe/Chisinau

[❌ Delete Alert] [💰 Show Price]
[➕ Create New]
```

## Common Use Cases

### Day Trading

Set multiple alerts for quick price movements:
```
/watch btc pct>-2%:5m
/watch btc pct<2%:5m
/watch eth pct>-2%:5m
/watch eth pct<2%:5m
```

### Long-term Holding

Set alerts for significant price changes:
```
/watch btc price<40000
/watch btc price>60000
/watch eth price<2500
/watch eth price>3500
```

### Portfolio Monitoring

Monitor multiple cryptocurrencies:
```
/watch btc pct>-5%:1h
/watch eth pct>-5%:1h
/watch sol pct>-5%:1h
/watch ada pct>-5%:1h
```

### Risk Management

Set stop-loss alerts:
```
/watch btc pct>-10%:24h
/watch eth pct>-10%:24h
```

## Tips and Best Practices

1. **Use specific conditions** - More specific alerts reduce false positives
2. **Combine price and percentage** - Use both for better coverage
3. **Set reasonable thresholds** - Avoid alerts that trigger too frequently
4. **Monitor multiple timeframes** - Use different periods (15m, 1h, 24h)
5. **Review alerts regularly** - Use `/alerts` to clean up old alerts
6. **Test with small thresholds** - Verify alerts work before setting important ones

## Troubleshooting Examples

### Alert Not Triggering

**Problem:** Set alert but no notification received

**Possible causes:**
- Condition syntax error
- Symbol doesn't exist
- Price hasn't reached threshold
- Rate limiting (wait 3 minutes)

**Solution:**
- Check alert syntax: `/alerts`
- Verify symbol: `/price btc`
- Check current price vs. threshold

### Too Many Notifications

**Problem:** Receiving too many alerts

**Solution:**
- Increase threshold values
- Use longer time periods (1h instead of 15m)
- Delete unnecessary alerts: `/unwatch <alert_id>`

### Symbol Not Found

**Problem:** `/price xyz` returns error

**Solution:**
- Use CoinGecko symbol IDs (usually lowercase)
- Common symbols: btc, eth, sol, ada, dot, matic
- Check CoinGecko website for full list

