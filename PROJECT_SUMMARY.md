# Project Summary

## Telegram Crypto Alert Bot

Полнофункциональный Telegram-бот для мониторинга криптовалют, создания алертов и отслеживания истории цен.

## Что было создано

### Структура проекта

```
crypto_bot/
├── bot/                    # Основной код бота
│   ├── handlers/          # Обработчики команд
│   │   ├── start.py       # /start, /help
│   │   ├── price.py       # /price
│   │   ├── alerts.py      # /watch, /unwatch, /alerts
│   │   └── history.py     # /history
│   ├── keyboards/         # Клавиатуры бота
│   ├── services/          # Сервисы
│   │   ├── coingecko.py   # CoinGecko API
│   │   ├── binance.py     # Binance API (опционально)
│   │   ├── alerts.py      # Управление алертами в Redis
│   │   └── watcher.py     # Фоновый мониторинг цен
│   ├── utils/             # Утилиты
│   │   ├── formatters.py  # Форматирование сообщений
│   │   └── validators.py  # Валидация входных данных
│   ├── config.py          # Конфигурация
│   └── main.py            # Точка входа
├── docker/                # Docker конфигурация
│   ├── Dockerfile
│   └── docker-compose.yml
├── tests/                 # Тесты
│   ├── test_validators.py
│   ├── test_formatters.py
│   └── conftest.py
├── requirements.txt       # Зависимости
├── README.md             # Основная документация
├── INSTALLATION.md       # Инструкция по установке
├── EXAMPLES.md           # Примеры использования
└── run.py                # Скрипт запуска
```

### Основной функционал

✅ **Команды бота:**
- `/start` - Приветствие и меню
- `/price <symbol>` - Текущая цена криптовалюты
- `/watch <symbol> <condition>` - Создание алерта
- `/unwatch <alert_id>` - Удаление алерта
- `/alerts` - Список активных алертов
- `/history <symbol> <period>` - История цен (1d, 7d, 30d)

✅ **Типы алертов:**
- По цене: `price<60000`, `price>65000`
- По проценту: `pct>-3%:15m`, `pct<2%:1h`

✅ **Фоновый воркер:**
- Автоматическая проверка цен каждые N секунд
- Проверка условий алертов
- Отправка уведомлений при срабатывании
- Rate limiting (не чаще 1 раза в 3 минуты)

✅ **Технологии:**
- Python 3.11+
- aiogram 3.x
- Redis для хранения алертов
- CoinGecko API для данных о ценах
- Binance API (опционально)
- Docker + Docker Compose
- loguru для логирования
- pytest для тестирования

### Файлы проекта

**Основные модули:**
- `bot/main.py` - Главный файл запуска бота
- `bot/config.py` - Конфигурация и загрузка переменных окружения
- `bot/services/coingecko.py` - Интеграция с CoinGecko API
- `bot/services/alerts.py` - Управление алертами в Redis
- `bot/services/watcher.py` - Фоновый мониторинг цен
- `bot/handlers/*.py` - Обработчики команд пользователя

**Конфигурация:**
- `.env.example` - Пример файла с переменными окружения
- `requirements.txt` - Python зависимости
- `docker/docker-compose.yml` - Docker Compose конфигурация
- `docker/Dockerfile` - Docker образ

**Документация:**
- `README.md` - Основная документация
- `INSTALLATION.md` - Подробная инструкция по установке
- `EXAMPLES.md` - Примеры использования

**Тесты:**
- `tests/test_validators.py` - Тесты валидации
- `tests/test_formatters.py` - Тесты форматирования
- `pytest.ini` - Конфигурация pytest

### Быстрый старт

1. **Установка зависимостей:**
   ```bash
   pip install -r requirements.txt
   ```

2. **Настройка .env:**
   ```bash
   cp .env.example .env
   # Добавить TELEGRAM_TOKEN
   ```

3. **Запуск Redis:**
   ```bash
   docker run -d -p 6379:6379 redis:7-alpine
   ```

4. **Запуск бота:**
   ```bash
   python run.py
   ```

### Docker запуск

```bash
docker-compose -f docker/docker-compose.yml up -d
```

### Особенности реализации

1. **Асинхронная архитектура** - Все операции используют async/await
2. **Модульная структура** - Разделение на handlers, services, utils
3. **Валидация входных данных** - Проверка символов, условий, периодов
4. **Форматирование сообщений** - Красивые сообщения с эмодзи и форматированием
5. **Rate limiting** - Защита от спама уведомлений
6. **Обработка ошибок** - Логирование и пользовательские сообщения об ошибках
7. **Тесты** - Unit тесты для основных функций
8. **Docker поддержка** - Готовая конфигурация для деплоя

### Что нужно для запуска

1. Python 3.11+
2. Redis (локально или Docker)
3. Telegram Bot Token от @BotFather
4. (Опционально) CoinGecko Pro API ключ для увеличения лимитов

### Следующие шаги

1. Получить Telegram Bot Token от @BotFather
2. Настроить `.env` файл
3. Запустить Redis
4. Запустить бота
5. Протестировать команды

### Дополнительная информация

- Полная документация: `README.md`
- Инструкция по установке: `INSTALLATION.md`
- Примеры использования: `EXAMPLES.md`

---

**Проект готов к использованию!** 🚀

