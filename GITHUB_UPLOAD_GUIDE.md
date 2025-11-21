# Руководство по загрузке на GitHub

## Проблема с 100+ файлами

GitHub имеет некоторые ограничения:
- **Веб-интерфейс**: Не рекомендуется загружать >100 файлов через веб-интерфейс
- **Размер файла**: Максимум 100MB на файл (50MB рекомендуется)
- **Размер репозитория**: Рекомендуется <1GB для хорошей производительности

## Решение

### Вариант 1: Через Git CLI (рекомендуется)

Если у вас **меньше 100 файлов** (у нас всего 19), можно загрузить все сразу:

```powershell
# 1. Добавьте все файлы
git add .

# 2. Проверьте статус
git status

# 3. Сделайте коммит
git commit -m "feat: add complete bot implementation"

# 4. Подключите remote (если еще не сделано)
git remote add origin https://github.com/Fsab228/telegram-crypto-alert-bot.git

# 5. Синхронизируйте с GitHub
git pull origin main --allow-unrelated-histories
git push origin main
```

### Вариант 2: Поэтапная загрузка (если файлов >100)

Если файлов много, разбейте на части:

```powershell
# Шаг 1: Основной код
git add bot/ requirements*.txt .gitignore .env.example
git commit -m "feat: add core bot files"

# Шаг 2: Тесты
git add tests/ pytest.ini
git commit -m "feat: add tests"

# Шаг 3: Docker
git add docker/
git commit -m "feat: add docker configuration"

# Шаг 4: Документация
git add *.md LICENSE
git commit -m "docs: add documentation"

# Шаг 5: Скрипты
git add *.py run.py
git commit -m "feat: add scripts"

# Финальный push
git push origin main
```

### Вариант 3: Использование скрипта

Запустите автоматический скрипт:

```powershell
.\push_to_github.ps1
```

Скрипт автоматически:
- Проверит количество файлов
- Найдет большие файлы
- Предложит оптимальную стратегию
- Покажет команды для выполнения

## Проверка перед загрузкой

### 1. Убедитесь, что .env в .gitignore

```powershell
Select-String -Path ".gitignore" -Pattern "^\.env$"
```

Если ничего не найдено, добавьте `.env` в `.gitignore`.

### 2. Проверьте размер файлов

```powershell
Get-ChildItem -Recurse -File | Where-Object { $_.Length -gt 50MB }
```

Если найдены большие файлы, используйте Git LFS или удалите их.

### 3. Проверьте, что venv не отслеживается

```powershell
git ls-files | Select-String -Pattern "venv"
```

Если найдены файлы из venv, удалите их из индекса:

```powershell
git rm -r --cached venv/
git rm -r --cached venv312/
```

## Решение проблем

### Проблема: "remote: error: File is too large"

**Решение**: Используйте Git LFS для больших файлов:

```powershell
# Установите Git LFS
git lfs install

# Отслеживайте большие файлы
git lfs track "*.bin"
git lfs track "*.so"

# Добавьте .gitattributes
git add .gitattributes
```

### Проблема: "error: failed to push some refs"

**Решение**: Сначала сделайте pull:

```powershell
git pull origin main --allow-unrelated-histories
# Разрешите конфликты, если есть
git push origin main
```

### Проблема: "Authentication failed"

**Решение**: Используйте Personal Access Token:

1. GitHub → Settings → Developer settings → Personal access tokens
2. Создайте токен с правами `repo`
3. Используйте токен вместо пароля:

```powershell
git remote set-url origin https://YOUR_TOKEN@github.com/Fsab228/telegram-crypto-alert-bot.git
```

## Быстрая проверка

Перед push выполните:

```powershell
# Проверка файлов
git status

# Проверка размера
git count-objects -vH

# Проверка секретов (опционально)
# Используйте git-secrets или gitleaks
```

## Итоговая команда (для нашего проекта)

У нас всего **19 файлов**, поэтому можно загрузить все сразу:

```powershell
cd F:\crypto_bot
git add .
git commit -m "feat: add complete bot implementation"
git remote add origin https://github.com/Fsab228/telegram-crypto-alert-bot.git
git pull origin main --allow-unrelated-histories
git push origin main
```

Готово! 🚀

