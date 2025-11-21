# Настройка Redis для Crypto Bot

## Вариант 1: Облачный Redis (Upstash) - Рекомендуется

### Шаги:

1. **Зарегистрируйтесь на Upstash:**
   - Перейдите на https://upstash.com/
   - Зарегистрируйтесь (можно через GitHub/Google)

2. **Создайте Redis базу данных:**
   - Нажмите "Create Database"
   - Выберите "Redis"
   - Выберите регион (ближайший к вам)
   - Нажмите "Create"

3. **Получите данные подключения:**
   - После создания базы откройте её
   - Скопируйте:
     - **UPSTASH_REDIS_REST_URL** (или **REDIS_HOST**)
     - **UPSTASH_REDIS_REST_TOKEN** (или **REDIS_PASSWORD**)
     - **PORT** (обычно 6379)

4. **Обновите файл `.env`:**
   ```
   REDIS_HOST=your-redis-host.upstash.io
   REDIS_PORT=6379
   REDIS_PASSWORD=your-redis-password
   REDIS_DB=0
   ```

### Преимущества:
- ✅ Бесплатный план (10,000 команд/день)
- ✅ Не требует установки
- ✅ Работает сразу
- ✅ Надежный и быстрый

---

## Вариант 2: Установить Redis для Windows

### Через WSL2 (рекомендуется):

1. **Установите WSL2:**
   ```powershell
   wsl --install
   ```
   Перезагрузите компьютер после установки.

2. **Установите Redis в WSL:**
   ```bash
   wsl
   sudo apt update
   sudo apt install redis-server
   redis-server
   ```

### Через Memurai (Windows-версия Redis):

1. Скачайте Memurai: https://www.memurai.com/get-memurai
2. Установите
3. Запустите службу Memurai

---

## Вариант 3: Установить Docker Desktop

1. Скачайте Docker Desktop: https://www.docker.com/products/docker-desktop/
2. Установите и перезапустите компьютер
3. Запустите Redis:
   ```powershell
   cd F:\crypto_bot\docker
   docker compose up redis -d
   ```

---

## Быстрый старт с Upstash (5 минут)

1. Зарегистрируйтесь на https://upstash.com/
2. Создайте Redis базу
3. Скопируйте данные подключения
4. Обновите `.env` файл
5. Запустите бота!

