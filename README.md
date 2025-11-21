# Telegram Crypto Alert Bot

A fully-featured Telegram bot for monitoring cryptocurrency prices, setting up price alerts, and tracking price history. Built with Python 3.11+, aiogram 3.x, and Redis.

## Quick Start

```bash
# 1. Clone and install
git clone <repository-url>
cd crypto_bot
pip install -r requirements.txt

# 2. Configure
cp .env.example .env
# Edit .env and add your TELEGRAM_TOKEN

# 3. Start Redis (choose one):
# Option A: Docker
docker run -d -p 6379:6379 redis:7-alpine

# Option B: Cloud Redis (Upstash - free tier)
# Sign up at https://upstash.com, create Redis database, update .env

# 4. Run bot
python -m bot.main
```

## Features

- Real-time cryptocurrency price monitoring via CoinGecko API
- Custom price alerts with flexible conditions (price thresholds, percentage changes)
- Price history tracking (1d, 7d, 30d periods)
- Background watcher for automatic alert notifications
- Rate limiting to prevent notification spam
- Redis-based alert storage for reliability
- Docker support for easy deployment
- Fully asynchronous architecture

## Prerequisites

- Python 3.11 or higher (3.12 recommended)
- Redis server (local or cloud)
- Telegram Bot Token from [@BotFather](https://t.me/BotFather)
- CoinGecko API key (optional, but recommended for higher rate limits)

## Installation

### Local Setup

1. **Clone repository:**
   ```bash
   git clone <repository-url>
   cd crypto_bot
   ```

2. **Create virtual environment:**
   ```bash
   python -m venv venv
   source venv/bin/activate  # On Windows: venv\Scripts\activate
   ```

3. **Install dependencies:**
   ```bash
   pip install -r requirements.txt
   ```

4. **Configure environment:**
   ```bash
   cp .env.example .env
   # Edit .env and add your credentials
   ```

5. **Start Redis:**
   - **Docker:** `docker run -d -p 6379:6379 redis:7-alpine`
   - **Cloud (Upstash):** Sign up at https://upstash.com, create Redis database
   - **Local:** Install Redis from https://redis.io/download

6. **Run bot:**
   ```bash
   python -m bot.main
   ```

### Docker Deployment

```bash
cd docker
cp ../.env.example ../.env
# Edit ../.env with your settings
docker-compose up -d
```

View logs: `docker-compose logs -f bot`

## Configuration

### Environment Variables

Create `.env` file:

```env
# Required
TELEGRAM_TOKEN=your_telegram_bot_token_here

# Optional - CoinGecko API (recommended for higher limits)
COINGECKO_API_KEY=your_coingecko_api_key_here

# Optional - Binance API
BINANCE_API_KEY=
BINANCE_API_SECRET=

# Redis Configuration
REDIS_HOST=localhost          # or your.upstash.io
REDIS_PORT=6379
REDIS_DB=0
REDIS_PASSWORD=              # required for cloud Redis

# Bot Settings
ALERT_CHECK_INTERVAL=10      # seconds between price checks
RATE_LIMIT_MINUTES=3         # minutes between alert notifications
TIMEZONE=Europe/Chisinau     # timezone for notifications

# Logging
LOG_LEVEL=INFO
```

### Getting API Keys

**Telegram Bot Token:**
1. Open [@BotFather](https://t.me/BotFather) in Telegram
2. Send `/newbot` and follow instructions
3. Copy the token to `.env`

**CoinGecko API Key (optional):**
1. Sign up at https://www.coingecko.com/en/api
2. Get free API key (10,000 calls/month)
3. Add to `.env` for higher rate limits

**Redis Setup:**
- **Local:** Install Redis or use Docker
- **Cloud (recommended):** Use [Upstash](https://upstash.com) free tier (10,000 commands/day)

## Usage

### Commands

| Command | Description | Example |
|---------|-------------|---------|
| `/start` | Start bot and show welcome message | `/start` |
| `/price <symbol>` | Get current price | `/price btc` |
| `/watch <symbol> <condition>` | Create price alert | `/watch btc price<60000` |
| `/unwatch <id>` | Delete alert by ID | `/unwatch abc12345` |
| `/unwatch <symbol>` | Delete all alerts for symbol | `/unwatch btc` |
| `/alerts` | List all active alerts | `/alerts` |
| `/history <symbol> <period>` | View price history | `/history btc 7d` |
| `/help` | Show help message | `/help` |

### Alert Conditions

**Price-based alerts:**
```
/watch btc price<60000    # Alert when BTC drops below $60,000
/watch eth price>3000     # Alert when ETH rises above $3,000
```

**Percentage-based alerts:**
```
/watch btc pct>-3%:15m    # Alert if BTC drops more than 3% in 15 minutes
/watch eth pct<2%:1h      # Alert if ETH rises more than 2% in 1 hour
/watch sol pct>-5%        # Alert if SOL drops more than 5% (defaults to 15m)
```

**Supported time periods:** `15m`, `1h`, `24h`

### Examples

**Get current price:**
```
/price btc
```

**Create alerts:**
```
/watch btc price<50000
/watch eth pct>-3%:15m
/watch sol price>100
```

**View alerts:**
```
/alerts
```

**View price history:**
```
/history btc 7d
/history eth 30d
```

## Project Structure

```
crypto_bot/
├── bot/
│   ├── handlers/          # Command handlers
│   │   ├── start.py       # /start, /help
│   │   ├── price.py       # /price
│   │   ├── alerts.py      # /watch, /unwatch, /alerts
│   │   └── history.py     # /history
│   ├── keyboards/         # Inline keyboards
│   ├── services/          # External services
│   │   ├── coingecko.py   # CoinGecko API client
│   │   ├── binance.py     # Binance API client (optional)
│   │   ├── alerts.py      # Alert management service
│   │   └── watcher.py     # Background price watcher
│   ├── utils/             # Utilities
│   │   ├── formatters.py  # Message formatting
│   │   └── validators.py  # Input validation
│   ├── config.py          # Configuration
│   └── main.py            # Bot entry point
├── docker/                # Docker configuration
├── tests/                 # Unit tests
├── requirements.txt       # Dependencies
├── .env.example          # Environment template
└── README.md
```

## Architecture

### Components

1. **Handlers** - Process user commands and messages
2. **Services** - Interact with external APIs (CoinGecko, Binance)
3. **Alert Service** - Manages alerts in Redis
4. **Price Watcher** - Background service that checks prices and triggers alerts
5. **Formatters** - Format messages for display
6. **Validators** - Validate user input

### Data Flow

1. User sends command → Handler processes it
2. Handler calls service (CoinGecko, AlertService)
3. Service returns data → Handler formats and sends response
4. Background watcher periodically checks prices
5. When condition met → Alert triggered → Notification sent

## Testing

Run tests:
```bash
pytest tests/
```

With coverage:
```bash
pytest --cov=bot tests/
```

## API Rate Limits

- **CoinGecko Free Tier:** 10-50 calls/minute (varies)
- **CoinGecko Pro:** Higher limits with API key
- **Binance:** 1200 requests/minute (with API key)
- **Telegram:** No strict limits for bots

The bot includes rate limiting for alerts (default: 1 notification per 3 minutes per alert).

## Troubleshooting

### Bot doesn't start

- Verify `TELEGRAM_TOKEN` is set in `.env`
- Check Redis is running and accessible
- Review logs in `logs/bot.log`

### Alerts not triggering

- Verify alert condition syntax is correct
- Check that symbol exists on CoinGecko
- Ensure Redis is running and alerts are stored
- Check bot logs for errors

### Redis connection errors

- Verify Redis is running: `redis-cli ping`
- Check `REDIS_HOST` and `REDIS_PORT` in `.env`
- If using cloud Redis, verify password is correct
- If using Docker, ensure Redis container is healthy

### Price data not loading

- Check internet connection
- Verify CoinGecko API is accessible
- Review logs for API errors
- Consider using CoinGecko Pro API key for higher limits

## Development

### Adding New Features

1. Create handler in `bot/handlers/`
2. Add service methods if needed in `bot/services/`
3. Update routers in `bot/main.py`
4. Add tests in `tests/`

### Code Style

- Follow PEP 8
- Use type hints
- Add docstrings to functions
- Use async/await for I/O operations

## License

MIT License

## Acknowledgments

- [aiogram](https://github.com/aiogram/aiogram) - Modern Telegram Bot Framework
- [CoinGecko](https://www.coingecko.com/) - Cryptocurrency data API
- [Redis](https://redis.io/) - In-memory data store

## Support

For issues and questions, please open an issue on GitHub.
