# Настройка и загрузка на GitHub

## Шаг 1: Настройте Git (если еще не настроен)

```powershell
git config --global user.name "Ваше Имя"
git config --global user.email "your.email@example.com"
```

Или только для этого репозитория:
```powershell
cd F:\crypto_bot
git config user.name "Ваше Имя"
git config user.email "your.email@example.com"
```

## Шаг 2: Сделайте первый коммит

```powershell
cd F:\crypto_bot
git commit -m "feat: initial commit - Telegram Crypto Alert Bot"
```

## Шаг 3: Создайте репозиторий на GitHub

1. Перейдите на https://github.com/new
2. Введите название репозитория (например: `telegram-crypto-alert-bot`)
3. Выберите Public или Private
4. **НЕ** добавляйте README, .gitignore или лицензию (они уже есть)
5. Нажмите "Create repository"

## Шаг 4: Подключите локальный репозиторий к GitHub

GitHub покажет инструкции, но вот команды:

```powershell
cd F:\crypto_bot
git remote add origin https://github.com/YOUR_USERNAME/YOUR_REPO_NAME.git
git branch -M main
git push -u origin main
```

Или если используете SSH:
```powershell
git remote add origin git@github.com:YOUR_USERNAME/YOUR_REPO_NAME.git
git branch -M main
git push -u origin main
```

## Готово!

После этого ваш код будет на GitHub. Не забудьте:
- ✅ `.env` уже в `.gitignore` - секреты не попадут в репозиторий
- ✅ `.env.example` содержит шаблон для других пользователей
- ✅ README.md содержит инструкции по установке

