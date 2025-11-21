# Скрипт для безопасной загрузки проекта на GitHub
# Разбивает коммит на части, если нужно

Write-Host "=== GitHub Upload Helper ===" -ForegroundColor Cyan
Write-Host ""

# Проверка Git
if (-not (Test-Path ".git")) {
    Write-Host "Инициализация Git репозитория..." -ForegroundColor Yellow
    git init
}

# Проверка remote
$remote = git remote get-url origin 2>$null
if (-not $remote) {
    Write-Host "Remote не настроен. Добавьте его:" -ForegroundColor Yellow
    Write-Host "  git remote add origin https://github.com/Fsab228/telegram-crypto-alert-bot.git" -ForegroundColor Gray
    exit 1
}

Write-Host "Remote: $remote" -ForegroundColor Green
Write-Host ""

# Подсчет файлов
Write-Host "Анализ файлов..." -ForegroundColor Cyan
$allFiles = Get-ChildItem -Recurse -File | Where-Object { 
    $_.FullName -notlike "*\venv\*" -and 
    $_.FullName -notlike "*\venv312\*" -and 
    $_.FullName -notlike "*\.git\*"
}

$totalFiles = $allFiles.Count
$totalSize = [math]::Round(($allFiles | Measure-Object -Property Length -Sum).Sum / 1MB, 2)

Write-Host "  Всего файлов: $totalFiles" -ForegroundColor White
Write-Host "  Общий размер: $totalSize MB" -ForegroundColor White
Write-Host ""

# Проверка больших файлов
$largeFiles = $allFiles | Where-Object { $_.Length -gt 50MB }
if ($largeFiles) {
    Write-Host "ВНИМАНИЕ: Найдены большие файлы (>50MB):" -ForegroundColor Red
    $largeFiles | ForEach-Object { Write-Host "  $($_.FullName) - $([math]::Round($_.Length/1MB, 2)) MB" -ForegroundColor Yellow }
    Write-Host ""
    Write-Host "GitHub не поддерживает файлы >100MB через веб-интерфейс." -ForegroundColor Yellow
    Write-Host "Используйте Git LFS или удалите эти файлы." -ForegroundColor Yellow
    Write-Host ""
    $continue = Read-Host "Продолжить? (y/n)"
    if ($continue -ne "y") { exit 1 }
}

# Проверка .gitignore
if (-not (Test-Path ".gitignore")) {
    Write-Host "ВНИМАНИЕ: .gitignore не найден!" -ForegroundColor Red
    exit 1
}

# Проверка .env
if (Test-Path ".env") {
    Write-Host "ВНИМАНИЕ: .env файл найден!" -ForegroundColor Red
    Write-Host "Убедитесь, что .env в .gitignore" -ForegroundColor Yellow
    $envInGitignore = Select-String -Path ".gitignore" -Pattern "^\.env$" -Quiet
    if (-not $envInGitignore) {
        Write-Host "ОШИБКА: .env не в .gitignore!" -ForegroundColor Red
        exit 1
    }
}

Write-Host "=== Стратегия загрузки ===" -ForegroundColor Cyan
Write-Host ""

# Если файлов меньше 100, можно загрузить все сразу
if ($totalFiles -le 100) {
    Write-Host "Файлов меньше 100 - можно загрузить все сразу!" -ForegroundColor Green
    Write-Host ""
    Write-Host "Выполните следующие команды:" -ForegroundColor Cyan
    Write-Host ""
    Write-Host "1. Добавьте все файлы:" -ForegroundColor Yellow
    Write-Host "   git add ." -ForegroundColor White
    Write-Host ""
    Write-Host "2. Проверьте, что добавлено:" -ForegroundColor Yellow
    Write-Host "   git status" -ForegroundColor White
    Write-Host ""
    Write-Host "3. Сделайте коммит:" -ForegroundColor Yellow
    Write-Host "   git commit -m 'feat: add complete bot implementation'" -ForegroundColor White
    Write-Host ""
    Write-Host "4. Подключите remote (если еще не сделано):" -ForegroundColor Yellow
    Write-Host "   git remote add origin https://github.com/Fsab228/telegram-crypto-alert-bot.git" -ForegroundColor White
    Write-Host ""
    Write-Host "5. Синхронизируйте с GitHub:" -ForegroundColor Yellow
    Write-Host "   git pull origin main --allow-unrelated-histories" -ForegroundColor White
    Write-Host "   git push origin main" -ForegroundColor White
    Write-Host ""
} else {
    Write-Host "Файлов больше 100 - используем поэтапную загрузку" -ForegroundColor Yellow
    Write-Host ""
    
    # Разбиваем на группы
    $groups = @(
        @{Name="Core"; Pattern="bot/", "requirements*.txt", ".gitignore", ".env.example"},
        @{Name="Tests"; Pattern="tests/", "pytest.ini"},
        @{Name="Docker"; Pattern="docker/"},
        @{Name="Docs"; Pattern="*.md", "LICENSE"},
        @{Name="Scripts"; Pattern="*.py", "run.py"}
    )
    
    Write-Host "План поэтапной загрузки:" -ForegroundColor Cyan
    $groupNum = 1
    foreach ($group in $groups) {
        Write-Host "  $groupNum. $($group.Name)" -ForegroundColor White
        $groupNum++
    }
    Write-Host ""
    
    Write-Host "Выполните команды по порядку:" -ForegroundColor Yellow
    Write-Host ""
    
    $groupNum = 1
    foreach ($group in $groups) {
        Write-Host "# Шаг $groupNum: $($group.Name)" -ForegroundColor Cyan
        $patterns = $group.Pattern -join " "
        Write-Host "git add $patterns" -ForegroundColor White
        Write-Host "git commit -m 'feat: add $($group.Name.ToLower()) files'" -ForegroundColor White
        Write-Host ""
        $groupNum++
    }
    
    Write-Host "# Финальный шаг: Push" -ForegroundColor Cyan
    Write-Host "git push origin main" -ForegroundColor White
    Write-Host ""
}

Write-Host "=== Готово! ===" -ForegroundColor Green

